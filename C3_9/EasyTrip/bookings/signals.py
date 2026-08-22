from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Booking
from notifications.utils import send_notification


@receiver(post_save, sender=Booking)
def booking_notification(sender, instance, created, **kwargs):
    # Only fire on full saves, not partial update_fields saves
    if kwargs.get('update_fields'):
        return

    if created:
        send_notification(
            instance.user,
            title=f"Booking {instance.booking_id} Created",
            message=f"Your {instance.booking_type} booking has been created. Awaiting payment.",
            notif_type='GENERAL',
            booking_id=instance.booking_id
        )
    elif instance.status == 'CONFIRMED':
        send_notification(
            instance.user,
            title=f"Booking {instance.booking_id} Confirmed!",
            message=f"Your {instance.booking_type} booking is confirmed. Have a great trip!",
            notif_type='BOOKING_CONFIRMED',
            booking_id=instance.booking_id
        )
    elif instance.status == 'CANCELLED':
        send_notification(
            instance.user,
            title=f"Booking {instance.booking_id} Cancelled",
            message=f"Your booking has been cancelled. Refund of ₹{instance.refund_amount} added to wallet.",
            notif_type='BOOKING_CANCELLED',
            booking_id=instance.booking_id
        )
