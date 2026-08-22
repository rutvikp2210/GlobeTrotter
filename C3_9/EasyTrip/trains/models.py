from django.db import models


class TrainStation(models.Model):
    code = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=200)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.name} ({self.code})"


class Train(models.Model):
    TRAIN_TYPES = [
        ('RAJDHANI', 'Rajdhani Express'),
        ('SHATABDI', 'Shatabdi Express'),
        ('DURONTO', 'Duronto Express'),
        ('EXPRESS', 'Express'),
        ('SUPERFAST', 'Superfast'),
        ('VANDE_BHARAT', 'Vande Bharat'),
        ('TEJAS', 'Tejas Express'),
    ]
    train_number = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=200)
    train_type = models.CharField(max_length=20, choices=TRAIN_TYPES, default='EXPRESS')
    origin = models.ForeignKey(TrainStation, on_delete=models.CASCADE, related_name='train_departures')
    destination = models.ForeignKey(TrainStation, on_delete=models.CASCADE, related_name='train_arrivals')
    departure_time = models.TimeField()
    arrival_time = models.TimeField()
    runs_on = models.CharField(max_length=20, default='1234567')  # days 1=Mon..7=Sun
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.train_number} - {self.name}"


class TrainClass(models.Model):
    CLASS_CHOICES = [
        ('SL', 'Sleeper'),
        ('3A', 'Third AC'),
        ('2A', 'Second AC'),
        ('1A', 'First AC'),
        ('CC', 'Chair Car'),
        ('EC', 'Executive Chair Car'),
        ('2S', 'Second Sitting'),
    ]
    train = models.ForeignKey(Train, on_delete=models.CASCADE, related_name='classes')
    class_code = models.CharField(max_length=5, choices=CLASS_CHOICES)
    total_seats = models.IntegerField()
    available_seats = models.IntegerField()
    price = models.DecimalField(max_digits=8, decimal_places=2)

    def __str__(self):
        return f"{self.train} - {self.class_code}"


class TrainSchedule(models.Model):
    """Intermediate stops"""
    train = models.ForeignKey(Train, on_delete=models.CASCADE, related_name='schedule')
    station = models.ForeignKey(TrainStation, on_delete=models.CASCADE)
    arrival_time = models.TimeField(null=True, blank=True)
    departure_time = models.TimeField(null=True, blank=True)
    stop_number = models.IntegerField()
    distance_km = models.IntegerField(default=0)

    class Meta:
        ordering = ['stop_number']
