from django.db import models
from django.conf import settings
from decimal import Decimal

class Trip(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='trips')
    name = models.CharField(max_length=200)
    start_date = models.DateField()
    end_date = models.DateField()
    description = models.TextField(blank=True, null=True)
    cover_photo = models.ImageField(upload_to='trips/covers/', blank=True, null=True)
    is_public = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class TripStop(models.Model):
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name='stops')
    city = models.CharField(max_length=150)
    country = models.CharField(max_length=150, blank=True, null=True)
    arrival_date = models.DateField()
    departure_date = models.DateField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'arrival_date']

    def __str__(self):
        return f"{self.city} ({self.trip.name})"

class Activity(models.Model):
    ACTIVITY_TYPES = [
        ('SIGHTSEEING', 'Sightseeing'),
        ('FOOD', 'Food & Drink'),
        ('ADVENTURE', 'Adventure'),
        ('RELAXATION', 'Relaxation'),
        ('OTHER', 'Other'),
    ]
    stop = models.ForeignKey(TripStop, on_delete=models.CASCADE, related_name='activities')
    name = models.CharField(max_length=200)
    activity_type = models.CharField(max_length=20, choices=ACTIVITY_TYPES, default='OTHER')
    date = models.DateField()
    start_time = models.TimeField(blank=True, null=True)
    duration_hours = models.DecimalField(max_digits=4, decimal_places=1, default=1.0)
    estimated_cost = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    description = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ['date', 'start_time']

    def __str__(self):
        return self.name

class TripBudget(models.Model):
    trip = models.OneToOneField(Trip, on_delete=models.CASCADE, related_name='budget')
    total_budget = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    transport_allocation = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    stay_allocation = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    activities_allocation = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    meals_allocation = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))

    def __str__(self):
        return f"Budget for {self.trip.name}"
