from django.db import models
import uuid


def generate_booking_id():
    return 'MMT' + uuid.uuid4().hex[:8].upper()


class Booking(models.Model):
    BOOKING_TYPE = [
        ('FLIGHT', 'Flight'),
        ('HOTEL', 'Hotel'),
        ('TRAIN', 'Train'),
        ('BUS', 'Bus'),
        ('HOLIDAY', 'Holiday Package'),
    ]
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('CONFIRMED', 'Confirmed'),
        ('CANCELLED', 'Cancelled'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
    ]

    booking_id = models.CharField(max_length=20, unique=True, default=generate_booking_id)
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='bookings')
    booking_type = models.CharField(max_length=10, choices=BOOKING_TYPE)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    final_amount = models.DecimalField(max_digits=10, decimal_places=2)
    promo_code = models.CharField(max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    cancellation_reason = models.TextField(blank=True)
    refund_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return f"{self.booking_id} - {self.user.email} - {self.booking_type}"


class FlightBooking(models.Model):
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='flight_booking')
    flight = models.ForeignKey('flights.Flight', on_delete=models.CASCADE)
    passengers = models.JSONField()  # List of passenger details
    seat_numbers = models.JSONField(default=list)
    cabin_class = models.CharField(max_length=20)
    pnr_number = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"Flight Booking - {self.booking.booking_id}"


class HotelBooking(models.Model):
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='hotel_booking')
    hotel = models.ForeignKey('hotels.Hotel', on_delete=models.CASCADE)
    room_type = models.ForeignKey('hotels.RoomType', on_delete=models.CASCADE)
    check_in = models.DateField()
    check_out = models.DateField()
    guests = models.IntegerField(default=1)
    rooms = models.IntegerField(default=1)
    guest_details = models.JSONField(default=dict)
    special_requests = models.TextField(blank=True)
    confirmation_number = models.CharField(max_length=20, blank=True)

    @property
    def nights(self):
        return (self.check_out - self.check_in).days

    def __str__(self):
        return f"Hotel Booking - {self.booking.booking_id}"


class TrainBooking(models.Model):
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='train_booking')
    train = models.ForeignKey('trains.Train', on_delete=models.CASCADE)
    train_class = models.ForeignKey('trains.TrainClass', on_delete=models.CASCADE)
    journey_date = models.DateField()
    passengers = models.JSONField()
    pnr_number = models.CharField(max_length=20, blank=True)


class BusBooking(models.Model):
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='bus_booking')
    bus = models.ForeignKey('buses.Bus', on_delete=models.CASCADE)
    journey_date = models.DateField()
    passengers = models.JSONField()
    seat_numbers = models.JSONField(default=list)
    boarding_point = models.CharField(max_length=200)
    dropping_point = models.CharField(max_length=200)
    ticket_number = models.CharField(max_length=20, blank=True)


class HolidayBooking(models.Model):
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='holiday_booking')
    package = models.ForeignKey('holidays.HolidayPackage', on_delete=models.CASCADE)
    departure = models.ForeignKey('holidays.PackageDeparture', on_delete=models.SET_NULL, null=True)
    num_adults = models.IntegerField(default=2)
    num_children = models.IntegerField(default=0)
    travelers = models.JSONField(default=list)
    special_requests = models.TextField(blank=True)


class PromoCode(models.Model):
    code = models.CharField(max_length=20, unique=True)
    description = models.CharField(max_length=200)
    discount_type = models.CharField(max_length=10, choices=[('PERCENT', 'Percentage'), ('FIXED', 'Fixed Amount')])
    discount_value = models.DecimalField(max_digits=8, decimal_places=2)
    max_discount = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    min_booking_amount = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    valid_from = models.DateTimeField()
    valid_to = models.DateTimeField()
    usage_limit = models.IntegerField(default=100)
    used_count = models.IntegerField(default=0)
    applicable_on = models.CharField(max_length=20, default='ALL')  # ALL, FLIGHT, HOTEL etc.
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.code
