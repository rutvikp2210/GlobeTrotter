from django.db import models


class Notification(models.Model):
    NOTIF_TYPE = [
        ('BOOKING_CONFIRMED', 'Booking Confirmed'),
        ('BOOKING_CANCELLED', 'Booking Cancelled'),
        ('PAYMENT_SUCCESS', 'Payment Success'),
        ('PAYMENT_FAILED', 'Payment Failed'),
        ('PRICE_ALERT', 'Price Alert'),
        ('OFFER', 'Special Offer'),
        ('REMINDER', 'Travel Reminder'),
        ('REFUND', 'Refund Processed'),
        ('GENERAL', 'General'),
    ]

    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=200)
    message = models.TextField()
    notif_type = models.CharField(max_length=30, choices=NOTIF_TYPE, default='GENERAL')
    is_read = models.BooleanField(default=False)
    booking_id = models.CharField(max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.title}"


class PriceAlert(models.Model):
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='price_alerts')
    item_type = models.CharField(max_length=10)  # FLIGHT, HOTEL
    item_id = models.IntegerField()
    target_price = models.DecimalField(max_digits=10, decimal_places=2)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    triggered_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Price Alert: {self.user.username} - {self.item_type}#{self.item_id} @ ₹{self.target_price}"
