from django.contrib import admin
from .models import TrainStation, Train, TrainClass, TrainSchedule

admin.site.register(TrainStation)

@admin.register(Train)
class TrainAdmin(admin.ModelAdmin):
    list_display = ['train_number', 'name', 'train_type', 'origin', 'destination']
    search_fields = ['train_number', 'name']

admin.site.register(TrainClass)
admin.site.register(TrainSchedule)
