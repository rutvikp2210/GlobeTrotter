from django.db import models


class HotelAmenity(models.Model):
    name = models.CharField(max_length=100)
    icon = models.CharField(max_length=50, blank=True)  # icon class name

    def __str__(self):
        return self.name


class Hotel(models.Model):
    STAR_CHOICES = [(i, f'{i} Star') for i in range(1, 6)]
    PROPERTY_TYPE = [
        ('HOTEL', 'Hotel'),
        ('RESORT', 'Resort'),
        ('VILLA', 'Villa'),
        ('HOSTEL', 'Hostel'),
        ('APARTMENT', 'Apartment'),
        ('GUESTHOUSE', 'Guest House'),
    ]

    name = models.CharField(max_length=200)
    property_type = models.CharField(max_length=20, choices=PROPERTY_TYPE, default='HOTEL')
    description = models.TextField()
    star_rating = models.IntegerField(choices=STAR_CHOICES, default=3)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    country = models.CharField(max_length=100, default='India')
    address = models.TextField()
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    amenities = models.ManyToManyField(HotelAmenity, blank=True)
    check_in_time = models.TimeField(default='14:00')
    check_out_time = models.TimeField(default='12:00')
    cancellation_policy = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    thumbnail = models.ImageField(upload_to='hotels/', null=True, blank=True)
    avg_rating = models.DecimalField(max_digits=3, decimal_places=1, default=0)
    total_reviews = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.name}, {self.city}"


class HotelImage(models.Model):
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='hotels/gallery/')
    caption = models.CharField(max_length=200, blank=True)
    is_primary = models.BooleanField(default=False)


class RoomType(models.Model):
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name='room_types')
    name = models.CharField(max_length=100)  # e.g., Deluxe, Suite, Standard
    description = models.TextField(blank=True)
    max_occupancy = models.IntegerField(default=2)
    size_sqft = models.IntegerField(null=True, blank=True)
    bed_type = models.CharField(max_length=50, default='Double Bed')
    amenities = models.ManyToManyField(HotelAmenity, blank=True)
    price_per_night = models.DecimalField(max_digits=10, decimal_places=2)
    total_rooms = models.IntegerField(default=10)
    available_rooms = models.IntegerField(default=10)
    includes_breakfast = models.BooleanField(default=False)
    is_refundable = models.BooleanField(default=True)
    thumbnail = models.ImageField(upload_to='rooms/', null=True, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.hotel.name} - {self.name}"


class HotelOffer(models.Model):
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name='offers')
    title = models.CharField(max_length=200)
    description = models.TextField()
    discount_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    valid_from = models.DateField()
    valid_to = models.DateField()
    promo_code = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"{self.hotel.name} - {self.title}"
