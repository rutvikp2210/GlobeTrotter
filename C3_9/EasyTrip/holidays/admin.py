from django.contrib import admin
from .models import HolidayPackage, HolidayCategory, PackageImage, PackageDeparture

@admin.register(HolidayPackage)
class HolidayPackageAdmin(admin.ModelAdmin):
    list_display = ['title', 'destination', 'duration_days', 'price_per_person', 'is_featured', 'is_active']
    list_filter = ['category', 'includes_flight', 'is_featured', 'is_active']
    search_fields = ['title', 'destination']

admin.site.register(HolidayCategory)
admin.site.register(PackageImage)
admin.site.register(PackageDeparture)
