from django.db import models


class Airport(models.Model):
    code = models.CharField(max_length=3, unique=True)  # IATA code e.g. DEL, BOM
    name = models.CharField(max_length=200)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, default='India')
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    def __str__(self):
        return f"{self.city} ({self.code})"


class Airline(models.Model):
    code = models.CharField(max_length=3, unique=True)
    name = models.CharField(max_length=100)
    logo = models.ImageField(upload_to='airlines/', null=True, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Flight(models.Model):
    CABIN_CHOICES = [
        ('ECONOMY', 'Economy'),
        ('PREMIUM_ECONOMY', 'Premium Economy'),
        ('BUSINESS', 'Business'),
        ('FIRST', 'First Class'),
    ]

    airline = models.ForeignKey(Airline, on_delete=models.CASCADE, related_name='flights')
    flight_number = models.CharField(max_length=10)
    origin = models.ForeignKey(Airport, on_delete=models.CASCADE, related_name='departures')
    destination = models.ForeignKey(Airport, on_delete=models.CASCADE, related_name='arrivals')
    departure_time = models.DateTimeField()
    arrival_time = models.DateTimeField()
    cabin_class = models.CharField(max_length=20, choices=CABIN_CHOICES, default='ECONOMY')
    total_seats = models.IntegerField(default=180)
    available_seats = models.IntegerField(default=180)
    base_price = models.DecimalField(max_digits=10, decimal_places=2)
    current_price = models.DecimalField(max_digits=10, decimal_places=2)
    is_refundable = models.BooleanField(default=False)
    baggage_allowance = models.CharField(max_length=50, default='15 kg')
    meal_included = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ('flight_number', 'departure_time')

    def __str__(self):
        return f"{self.airline.code}{self.flight_number}: {self.origin.code} → {self.destination.code}"

    @property
    def duration(self):
        diff = self.arrival_time - self.departure_time
        hours, remainder = divmod(diff.seconds, 3600)
        minutes = remainder // 60
        return f"{hours}h {minutes}m"


class FlightSeat(models.Model):
    flight = models.ForeignKey(Flight, on_delete=models.CASCADE, related_name='seats')
    seat_number = models.CharField(max_length=5)
    seat_type = models.CharField(max_length=10, choices=[('WINDOW', 'Window'), ('MIDDLE', 'Middle'), ('AISLE', 'Aisle')])
    is_available = models.BooleanField(default=True)
    extra_charge = models.DecimalField(max_digits=6, decimal_places=2, default=0)

    def __str__(self):
        return f"{self.flight} - Seat {self.seat_number}"


class FlightSearchHistory(models.Model):
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, null=True, blank=True)
    origin = models.ForeignKey(Airport, on_delete=models.SET_NULL, null=True, related_name='+')
    destination = models.ForeignKey(Airport, on_delete=models.SET_NULL, null=True, related_name='+')
    travel_date = models.DateField()
    passengers = models.IntegerField(default=1)
    cabin_class = models.CharField(max_length=20, default='ECONOMY')
    searched_at = models.DateTimeField(auto_now_add=True)
