from .models import Notification


def notify_booking_confirmed(booking):
    Notification.objects.create(
        user=booking.user,
        title='Booking confirmed!',
        message=f"Your {booking.get_booking_type_display().lower()} booking "
                f"{booking.booking_id} is confirmed. Total paid: ₹{booking.final_amount}.",
        notif_type='BOOKING_CONFIRMED',
        booking_id=booking.booking_id,
    )


def notify_booking_cancelled(booking):
    Notification.objects.create(
        user=booking.user,
        title='Booking cancelled',
        message=f"Your booking {booking.booking_id} has been cancelled. "
                f"Refund amount: ₹{booking.refund_amount}.",
        notif_type='BOOKING_CANCELLED',
        booking_id=booking.booking_id,
    )


def notify_payment_failed(booking, reason=''):
    Notification.objects.create(
        user=booking.user,
        title='Payment failed',
        message=f"Your payment for booking {booking.booking_id} could not be completed. "
                f"{reason}".strip(),
        notif_type='PAYMENT_FAILED',
        booking_id=booking.booking_id,
    )


def notify_refund_processed(booking, amount):
    Notification.objects.create(
        user=booking.user,
        title='Refund processed',
        message=f"₹{amount} has been refunded for booking {booking.booking_id}.",
        notif_type='REFUND_PROCESSED',
        booking_id=booking.booking_id,
    )
