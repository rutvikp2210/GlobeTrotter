from django.db import models


class BusOperator(models.Model):
    name = models.CharField(max_length=200)
    logo = models.ImageField(upload_to='buses/', null=True, blank=True)
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=0)
    total_reviews = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Bus(models.Model):
    BUS_TYPES = [
        ('AC_SEATER', 'AC Seater'),
        ('NON_AC_SEATER', 'Non-AC Seater'),
        ('AC_SLEEPER', 'AC Sleeper'),
        ('NON_AC_SLEEPER', 'Non-AC Sleeper'),
        ('VOLVO', 'Volvo Multi-Axle'),
        ('LUXURY', 'Luxury'),
    ]
    operator = models.ForeignKey(BusOperator, on_delete=models.CASCADE, related_name='buses')
    bus_number = models.CharField(max_length=20)
    bus_type = models.CharField(max_length=20, choices=BUS_TYPES)
    origin_city = models.CharField(max_length=100)
    destination_city = models.CharField(max_length=100)
    departure_time = models.DateTimeField()
    arrival_time = models.DateTimeField()
    total_seats = models.IntegerField(default=40)
    available_seats = models.IntegerField(default=40)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    amenities = models.JSONField(default=list)  # ['WiFi', 'AC', 'Charging Point']
    boarding_points = models.JSONField(default=list)
    dropping_points = models.JSONField(default=list)
    cancellation_policy = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.operator.name}: {self.origin_city} → {self.destination_city}"

    @property
    def duration(self):
        diff = self.arrival_time - self.departure_time
        hours, remainder = divmod(diff.seconds, 3600)
        minutes = remainder // 60
        return f"{hours}h {minutes}m"


class BusSeat(models.Model):
    SEAT_TYPE = [('LOWER', 'Lower'), ('UPPER', 'Upper'), ('SIDE_LOWER', 'Side Lower'), ('SIDE_UPPER', 'Side Upper')]
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE, related_name='seats')
    seat_number = models.CharField(max_length=5)
    seat_type = models.CharField(max_length=15, choices=SEAT_TYPE, default='LOWER')
    is_available = models.BooleanField(default=True)
    is_ladies = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.bus} - Seat {self.seat_number}"
