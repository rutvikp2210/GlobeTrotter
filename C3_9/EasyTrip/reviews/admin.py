from django.contrib import admin
from .models import Review, ReviewImage

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['user', 'item_type', 'item_id', 'rating', 'is_verified', 'is_approved', 'created_at']
    list_filter = ['item_type', 'is_verified', 'is_approved']
    actions = ['approve_reviews']

    def approve_reviews(self, request, queryset):
        queryset.update(is_approved=True)
    approve_reviews.short_description = "Approve selected reviews"

admin.site.register(ReviewImage)
