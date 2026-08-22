from django.contrib import admin
from .models import Hotel, HotelImage, RoomType, HotelAmenity, HotelOffer

@admin.register(Hotel)
class HotelAdmin(admin.ModelAdmin):
    list_display = ['name', 'city', 'star_rating', 'avg_rating', 'is_active']
    list_filter = ['star_rating', 'property_type', 'is_active']
    search_fields = ['name', 'city']

@admin.register(RoomType)
class RoomTypeAdmin(admin.ModelAdmin):
    list_display = ['hotel', 'name', 'price_per_night', 'available_rooms']

admin.site.register(HotelAmenity)
admin.site.register(HotelImage)
admin.site.register(HotelOffer)
