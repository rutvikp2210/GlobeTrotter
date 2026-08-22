from django.contrib import admin
from .models import Notification, PriceAlert

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'title', 'notif_type', 'is_read', 'created_at']
    list_filter = ['notif_type', 'is_read']

admin.site.register(PriceAlert)
