from django.contrib import admin
from .models import Booking, FlightBooking, HotelBooking, TrainBooking, BusBooking, HolidayBooking, PromoCode

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['booking_id', 'user', 'booking_type', 'status', 'final_amount', 'created_at']
    list_filter = ['booking_type', 'status']
    search_fields = ['booking_id', 'user__email']
    readonly_fields = ['booking_id', 'created_at', 'updated_at']

@admin.register(PromoCode)
class PromoCodeAdmin(admin.ModelAdmin):
    list_display = ['code', 'discount_type', 'discount_value', 'usage_limit', 'used_count', 'valid_to', 'is_active']

admin.site.register(FlightBooking)
admin.site.register(HotelBooking)
admin.site.register(TrainBooking)
admin.site.register(BusBooking)
admin.site.register(HolidayBooking)
