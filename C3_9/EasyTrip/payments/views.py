import random
import string
from rest_framework import generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import Payment, Refund
from .serializers import PaymentSerializer, InitiatePaymentSerializer
from bookings.models import Booking


def _generate_transaction_id(prefix):
    suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
    return f"{prefix}_{suffix}"


class InitiatePaymentView(APIView):
    """Simulated payment processor (no external payment gateway).

    Card / UPI / Net Banking / EMI all go through basic format validation
    (done in the serializer — Luhn check on card numbers, UPI ID shape,
    expiry date, etc.) and are then marked SUCCESS immediately, exactly
    like a sandbox/test payment gateway would behave. No real money moves
    and nothing is sent to any third-party service.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = InitiatePaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        booking = get_object_or_404(Booking, booking_id=data['booking_id'], user=request.user)

        if booking.status != 'PENDING':
            return Response({'error': 'Booking is not in a payable state.'}, status=400)

        method = data['payment_method']

        # ── WALLET PAYMENT ──────────────────────────────────────────────────
        if method == 'WALLET':
            if request.user.mmt_wallet_balance < booking.final_amount:
                return Response({'error': 'Insufficient wallet balance.'}, status=400)

            request.user.mmt_wallet_balance -= booking.final_amount
            request.user.save()

            payment = Payment.objects.create(
                booking=booking, user=request.user,
                amount=booking.final_amount,
                payment_method='WALLET', status='SUCCESS',
                transaction_id=_generate_transaction_id('WALLET')
            )
            booking.status = 'CONFIRMED'
            booking.save()
            return Response({'status': 'success', 'payment': PaymentSerializer(payment).data})

        # ── CARD / UPI / NET_BANKING / EMI (simulated) ──────────────────────
        # Validation already happened in the serializer. If we got this far,
        # the "payment" is treated as successful — same as a test-mode
        # gateway would behave once the form passes basic checks.
        masked_detail = ''
        if method == 'CARD':
            card_number = ''.join(filter(str.isdigit, data.get('card_number', '')))
            masked_detail = f"CARD_ENDING_{card_number[-4:]}"
        elif method == 'UPI':
            masked_detail = data.get('upi_id', '')
        elif method == 'NET_BANKING':
            masked_detail = data.get('bank', '')
        elif method == 'EMI':
            masked_detail = 'EMI'

        payment = Payment.objects.create(
            booking=booking, user=request.user,
            amount=booking.final_amount,
            payment_method=method,
            status='SUCCESS',
            transaction_id=_generate_transaction_id(method),
        )
        booking.status = 'CONFIRMED'
        booking.save()

        return Response({
            'status': 'success',
            'payment': PaymentSerializer(payment).data,
            'booking_id': booking.booking_id,
            'detail': masked_detail,
        })


class PaymentHistoryView(generics.ListAPIView):
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Payment.objects.filter(user=self.request.user).order_by('-created_at')

