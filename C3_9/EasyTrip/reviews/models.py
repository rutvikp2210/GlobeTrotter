from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class Review(models.Model):
    ITEM_TYPE = [
        ('HOTEL', 'Hotel'),
        ('FLIGHT', 'Flight'),
        ('BUS', 'Bus'),
        ('HOLIDAY', 'Holiday Package'),
    ]

    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='reviews')
    booking = models.ForeignKey('bookings.Booking', on_delete=models.SET_NULL, null=True, blank=True)
    item_type = models.CharField(max_length=10, choices=ITEM_TYPE)
    item_id = models.IntegerField()
    rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    title = models.CharField(max_length=200)
    content = models.TextField()
    pros = models.TextField(blank=True)
    cons = models.TextField(blank=True)
    is_verified = models.BooleanField(default=False)  # verified booking review
    is_approved = models.BooleanField(default=True)
    helpful_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'item_type', 'item_id')

    def __str__(self):
        return f"{self.user.username} - {self.item_type} #{self.item_id} - {self.rating}★"


class ReviewImage(models.Model):
    review = models.ForeignKey(Review, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='reviews/')


class ReviewHelpful(models.Model):
    review = models.ForeignKey(Review, on_delete=models.CASCADE, related_name='helpful_votes')
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE)

    class Meta:
        unique_together = ('review', 'user')
