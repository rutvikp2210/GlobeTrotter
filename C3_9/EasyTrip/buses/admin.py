from django.contrib import admin
from .models import BusOperator, Bus, BusSeat

@admin.register(Bus)
class BusAdmin(admin.ModelAdmin):
    list_display = ['bus_number', 'operator', 'origin_city', 'destination_city', 'departure_time', 'price']
    list_filter = ['bus_type']

admin.site.register(BusOperator)
admin.site.register(BusSeat)
