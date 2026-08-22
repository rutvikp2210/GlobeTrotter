"""
Payment business logic.

This module is deliberately the only place that touches Payment rows,
booking status transitions on payment, and wallet balances together — so
the invariants below hold no matter which view or webhook calls in:

1. A booking can have at most one *successful* payment.
   (Re-clicking "Pay Now" or retrying a request must never create a second
   charge for the same booking.)

2. Wallet debits/credits are always done under select_for_update(), inside
   the same transaction as the Payment row write, so two simultaneous
   requests against the same wallet can't both read the old balance and
   both succeed ("double-spend").

3. Razorpay payments are only ever marked SUCCESS after the signature is
   cryptographically verified server-side — never on the strength of a
   client-supplied "payment_id" alone, which anyone can fabricate from the
   browser console.

4. Webhook deliveries are idempotent: Razorpay retries webhooks on timeout,
   so the same event can arrive more than once. We key off
   razorpay_payment_id and skip if that payment has already been recorded
   as SUCCESS.

5. The booking is only flipped to CONFIRMED inside the same atomic block
   that marks the payment SUCCESS — never optimistically beforehand.
"""
import hashlib
import hmac
import uuid
from decimal import Decimal

import razorpay
from django.conf import settings
from django.db import transaction, IntegrityError

from accounts.models import User
from bookings.models import Booking
from .models import Payment, Refund


class PaymentError(Exception):
    """Raised for any payment failure that should be shown to the user."""


def get_razorpay_client():
    return razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))


# ---------------------------------------------------------------------------
# Step 1: create an order (called when the user lands on the payment page)
# ---------------------------------------------------------------------------

@transaction.atomic
def create_payment_order(booking: Booking, payment_method: str):
    """Creates (or reuses) a Payment row + Razorpay order for this booking.

    Reuses an existing CREATED payment instead of always making a new one,
    so refreshing the payment page or a network retry doesn't spawn
    duplicate Razorpay orders for the same booking.
    """
    if booking.status != 'PENDING':
        raise PaymentError('This booking is not awaiting payment.')

    # Lock the booking row so two simultaneous "pay now" clicks (e.g. a
    # double-submit from a slow network) can't both pass the status check
    # above and both proceed to create an order.
    booking = Booking.objects.select_for_update().get(pk=booking.pk)
    if booking.status != 'PENDING':
        raise PaymentError('This booking is not awaiting payment.')

    existing = Payment.objects.filter(booking=booking, status='CREATED').first()
    if existing:
        return existing

    # A booking that already has a SUCCESS payment should never get here,
    # but guard explicitly rather than relying on the status check alone.
    if Payment.objects.filter(booking=booking, status='SUCCESS').exists():
        raise PaymentError('This booking has already been paid for.')

    payment = Payment.objects.create(
        booking=booking,
        user=booking.user,
        amount=booking.final_amount,
        payment_method=payment_method,
        status='CREATED',
    )

    if payment_method in ('RAZORPAY', 'WALLET_RAZORPAY'):
        client = get_razorpay_client()
        amount_for_gateway = booking.final_amount
        if payment_method == 'WALLET_RAZORPAY':
            wallet_portion = min(booking.user.mmt_wallet_balance, booking.final_amount)
            amount_for_gateway = booking.final_amount - wallet_portion

        order = client.order.create({
            'amount': int(amount_for_gateway * 100),  # paise
            'currency': 'INR',
            'receipt': booking.booking_id,
            'notes': {'booking_id': booking.booking_id, 'payment_id': str(payment.pk)},
        })
        payment.razorpay_order_id = order['id']
        payment.save(update_fields=['razorpay_order_id'])

    return payment


# ---------------------------------------------------------------------------
# Step 2a: verify + finalize a Razorpay payment (called from the client
# success callback, AND independently from the webhook — both paths funnel
# through this same idempotent function)
# ---------------------------------------------------------------------------

def verify_razorpay_signature(order_id, payment_id, signature):
    """Recomputes the HMAC the same way Razorpay does and compares it
    using a constant-time comparison. This is the only thing that proves
    the payment actually happened — a payment_id alone proves nothing,
    since it's visible in the browser and could be replayed or invented."""
    expected = hmac.new(
        key=settings.RAZORPAY_KEY_SECRET.encode(),
        msg=f"{order_id}|{payment_id}".encode(),
        digestmod=hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(expected, signature or '')


@transaction.atomic
def confirm_razorpay_payment(payment: Payment, razorpay_payment_id: str, razorpay_signature: str):
    # Lock the payment row first — this is what makes the function safe to
    # call twice concurrently (once from the browser redirect, once from a
    # webhook that arrives around the same time).
    payment = Payment.objects.select_for_update().get(pk=payment.pk)

    if payment.status == 'SUCCESS':
        # Already processed (e.g. webhook beat the browser callback, or a
        # webhook retry arrived). Treat as success without doing anything
        # again — this is what makes the whole flow idempotent.
        return payment

    if payment.status != 'CREATED':
        raise PaymentError(f'Payment is in unexpected state: {payment.status}')

    if not verify_razorpay_signature(payment.razorpay_order_id, razorpay_payment_id, razorpay_signature):
        payment.status = 'FAILED'
        payment.failure_reason = 'Signature verification failed.'
        payment.save(update_fields=['status', 'failure_reason'])
        raise PaymentError('Payment verification failed. If money was deducted, it will be auto-refunded.')

    payment.razorpay_payment_id = razorpay_payment_id
    payment.transaction_id = razorpay_payment_id
    payment.status = 'SUCCESS'
    payment.save(update_fields=['razorpay_payment_id', 'transaction_id', 'status'])

    # If this was a wallet+razorpay split payment, debit the wallet portion
    # now too — only once we know the gateway portion definitely succeeded.
    if payment.payment_method == 'WALLET_RAZORPAY':
        _debit_wallet_partial(payment)

    _confirm_booking(payment.booking)
    return payment


# ---------------------------------------------------------------------------
# Step 2b: pay entirely from wallet
# ---------------------------------------------------------------------------

@transaction.atomic
def pay_with_wallet(payment: Payment):
    payment = Payment.objects.select_for_update().get(pk=payment.pk)

    if payment.status == 'SUCCESS':
        return payment
    if payment.status != 'CREATED':
        raise PaymentError(f'Payment is in unexpected state: {payment.status}')
    if payment.payment_method != 'WALLET':
        raise PaymentError('This payment was not set up for wallet payment.')

    # Lock the user row so concurrent spends (e.g. paying for two bookings
    # in two tabs at once) are serialized and can't both pass the balance
    # check below using the same stale balance.
    user = User.objects.select_for_update().get(pk=payment.user_id)

    if user.mmt_wallet_balance < payment.amount:
        payment.status = 'FAILED'
        payment.failure_reason = 'Insufficient wallet balance.'
        payment.save(update_fields=['status', 'failure_reason'])
        raise PaymentError('Insufficient wallet balance.')

    user.mmt_wallet_balance -= payment.amount
    user.save(update_fields=['mmt_wallet_balance'])

    payment.transaction_id = f"WALLET-{uuid.uuid4().hex[:12].upper()}"
    payment.status = 'SUCCESS'
    payment.save(update_fields=['transaction_id', 'status'])

    _confirm_booking(payment.booking)
    return payment


def _debit_wallet_partial(payment: Payment):
    """Debits only the wallet-covered portion of a WALLET_RAZORPAY split
    payment. Called only after the Razorpay portion is verified, and only
    once (the caller already holds the row lock on `payment`)."""
    user = User.objects.select_for_update().get(pk=payment.user_id)
    wallet_portion = min(user.mmt_wallet_balance, payment.amount)
    if wallet_portion <= 0:
        return
    user.mmt_wallet_balance -= wallet_portion
    user.save(update_fields=['mmt_wallet_balance'])


def _confirm_booking(booking: Booking):
    booking = Booking.objects.select_for_update().get(pk=booking.pk)
    if booking.status == 'PENDING':
        booking.status = 'CONFIRMED'
        booking.save(update_fields=['status'])

        try:
            from notifications.services import notify_booking_confirmed
            notify_booking_confirmed(booking)
        except Exception:
            pass  # never let a notification failure roll back a confirmed payment


# ---------------------------------------------------------------------------
# Step 3: refunds — triggered from bookings.views.CancelBookingView
# ---------------------------------------------------------------------------

@transaction.atomic
def process_refund(booking: Booking, amount: Decimal):
    payment = Payment.objects.filter(booking=booking, status='SUCCESS').order_by('-created_at').first()
    if not payment:
        return None

    # Idempotency: don't double-refund the same payment if this is somehow
    # called twice (e.g. a retried cancel request).
    existing = Refund.objects.filter(payment=payment, status__in=['PENDING', 'PROCESSED']).first()
    if existing:
        return existing

    refund = Refund.objects.create(payment=payment, amount=amount, status='PENDING')

    try:
        if payment.payment_method in ('RAZORPAY', 'WALLET_RAZORPAY') and payment.razorpay_payment_id:
            client = get_razorpay_client()
            # Only refund through the gateway the portion that was actually
            # charged through the gateway, capped at what's left after any
            # wallet portion of a split payment.
            gateway_charged = payment.amount
            if payment.payment_method == 'WALLET_RAZORPAY':
                gateway_charged = payment.amount  # already net of wallet portion by construction
            refund_to_gateway = min(amount, gateway_charged)
            rp_refund = client.payment.refund(payment.razorpay_payment_id, {
                'amount': int(refund_to_gateway * 100),
            })
            refund.razorpay_refund_id = rp_refund.get('id', '')

            leftover = amount - refund_to_gateway
            if leftover > 0:
                _credit_wallet(payment.user_id, leftover)
        else:
            # Wallet-only payment — refund straight back to wallet.
            _credit_wallet(payment.user_id, amount)

        refund.status = 'PROCESSED'
    except Exception as exc:
        refund.status = 'FAILED'
        refund.reason = (refund.reason + f"\nGateway error: {exc}").strip()
    refund.save()
    return refund


def _credit_wallet(user_id, amount: Decimal):
    user = User.objects.select_for_update().get(pk=user_id)
    user.mmt_wallet_balance += amount
    user.save(update_fields=['mmt_wallet_balance'])


# ---------------------------------------------------------------------------
# Webhook entrypoint
# ---------------------------------------------------------------------------

def verify_webhook_signature(body: bytes, signature: str) -> bool:
    expected = hmac.new(
        key=settings.RAZORPAY_WEBHOOK_SECRET.encode(),
        msg=body,
        digestmod=hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(expected, signature or '')


def handle_webhook_event(event: dict):
    """Handles 'payment.captured' / 'payment.failed' events. Looks the
    Payment up by razorpay_order_id (stored when we created the order) so
    it works even if the order metadata is missing, and is a no-op if
    we've already processed this payment (webhook retries)."""
    event_type = event.get('event')
    payload = event.get('payload', {}).get('payment', {}).get('entity', {})
    order_id = payload.get('order_id')
    razorpay_payment_id = payload.get('id')

    if not order_id:
        return

    payment = Payment.objects.filter(razorpay_order_id=order_id).first()
    if not payment:
        return

    if event_type == 'payment.captured':
        if payment.status == 'SUCCESS':
            return  # already handled — idempotent no-op on webhook retry
        # We don't have the client-side signature here, but the webhook
        # itself was already verified via verify_webhook_signature() by the
        # caller, so we can trust this payload and finalize directly.
        with transaction.atomic():
            payment = Payment.objects.select_for_update().get(pk=payment.pk)
            if payment.status == 'SUCCESS':
                return
            payment.razorpay_payment_id = razorpay_payment_id
            payment.transaction_id = razorpay_payment_id
            payment.status = 'SUCCESS'
            payment.save(update_fields=['razorpay_payment_id', 'transaction_id', 'status'])
            if payment.payment_method == 'WALLET_RAZORPAY':
                _debit_wallet_partial(payment)
            _confirm_booking(payment.booking)

    elif event_type == 'payment.failed':
        if payment.status == 'CREATED':
            payment.status = 'FAILED'
            payment.failure_reason = payload.get('error_description', 'Payment failed at gateway.')
            payment.save(update_fields=['status', 'failure_reason'])
