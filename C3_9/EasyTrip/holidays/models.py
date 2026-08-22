from django.db import models


class HolidayCategory(models.Model):
    name = models.CharField(max_length=100)  # Beach, Mountains, Adventure, etc.
    icon = models.CharField(max_length=50, blank=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class HolidayPackage(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    destination = models.CharField(max_length=200)
    country = models.CharField(max_length=100, default='India')
    category = models.ForeignKey(HolidayCategory, on_delete=models.SET_NULL, null=True, blank=True)
    duration_days = models.IntegerField()
    duration_nights = models.IntegerField()
    price_per_person = models.DecimalField(max_digits=10, decimal_places=2)
    original_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    includes_flight = models.BooleanField(default=False)
    includes_hotel = models.BooleanField(default=True)
    includes_meals = models.BooleanField(default=False)
    includes_transfers = models.BooleanField(default=True)
    min_persons = models.IntegerField(default=2)
    max_persons = models.IntegerField(default=20)
    thumbnail = models.ImageField(upload_to='holidays/', null=True, blank=True)
    avg_rating = models.DecimalField(max_digits=3, decimal_places=1, default=0)
    total_reviews = models.IntegerField(default=0)
    highlights = models.JSONField(default=list)  # List of highlights
    itinerary = models.JSONField(default=list)   # Day-wise plan
    inclusions = models.JSONField(default=list)
    exclusions = models.JSONField(default=list)
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.title} - {self.destination}"

    @property
    def discount_percent(self):
        if self.original_price and self.original_price > self.price_per_person:
            return round((1 - self.price_per_person / self.original_price) * 100)
        return 0


class PackageImage(models.Model):
    package = models.ForeignKey(HolidayPackage, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='holidays/gallery/')
    caption = models.CharField(max_length=200, blank=True)


class PackageDeparture(models.Model):
    """Available departure dates for a package"""
    package = models.ForeignKey(HolidayPackage, on_delete=models.CASCADE, related_name='departures')
    departure_date = models.DateField()
    return_date = models.DateField()
    available_slots = models.IntegerField(default=10)
    price_per_person = models.DecimalField(max_digits=10, decimal_places=2)  # can override package price

    def __str__(self):
        return f"{self.package.title} - {self.departure_date}"
