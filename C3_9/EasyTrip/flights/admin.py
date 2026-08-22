from django.contrib import admin
from .models import Airport, Airline, Flight, FlightSeat

@admin.register(Airport)
class AirportAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'city', 'country']
    search_fields = ['code', 'name', 'city']

@admin.register(Airline)
class AirlineAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'is_active']

@admin.register(Flight)
class FlightAdmin(admin.ModelAdmin):
    list_display = ['flight_number', 'airline', 'origin', 'destination', 'departure_time', 'current_price', 'available_seats']
    list_filter = ['airline', 'cabin_class', 'is_active']
    search_fields = ['flight_number']

admin.site.register(FlightSeat)
