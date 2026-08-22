from django.contrib.auth.models import AbstractUser
from django.db import models
import random
import string
from django.utils import timezone
from datetime import timedelta


class User(AbstractUser):
    phone = models.CharField(max_length=15, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=[('M', 'Male'), ('F', 'Female'), ('O', 'Other')], blank=True)
    profile_picture = models.ImageField(upload_to='profiles/', null=True, blank=True)
    mmt_wallet_balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.email or self.username


class LoginOTP(models.Model):
    """Stores 6-digit OTP for login verification sent to user email."""
    user       = models.ForeignKey(User, on_delete=models.CASCADE, related_name='login_otps')
    otp        = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used    = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']

    def is_valid(self):
        """OTP valid for 10 minutes."""
        return not self.is_used and timezone.now() < self.created_at + timedelta(minutes=10)

    @classmethod
    def generate_for(cls, user):
        """Delete old OTPs and create a fresh one."""
        cls.objects.filter(user=user).delete()  # delete all old OTPs (used & unused)
        otp = ''.join(random.choices(string.digits, k=6))
        return cls.objects.create(user=user, otp=otp)


class TravelerProfile(models.Model):
    """Saved traveler details for quick booking"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='travelers')
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=10, choices=[('M', 'Male'), ('F', 'Female'), ('O', 'Other')])
    passport_number = models.CharField(max_length=20, blank=True)
    nationality = models.CharField(max_length=50, blank=True)
    is_primary = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class SavedCard(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='saved_cards')
    card_last4 = models.CharField(max_length=4)
    card_brand = models.CharField(max_length=20)
    card_holder_name = models.CharField(max_length=100)
    expiry_month = models.IntegerField()
    expiry_year = models.IntegerField()
    is_default = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.card_brand} ****{self.card_last4}"


class WishList(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='wishlists')
    item_type = models.CharField(max_length=20)  # hotel, flight, holiday
    item_id = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'item_type', 'item_id')
