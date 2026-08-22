from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, TravelerProfile, SavedCard, WishList

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'phone', 'mmt_wallet_balance', 'is_verified']
    fieldsets = UserAdmin.fieldsets + (
        ('Extra Info', {'fields': ('phone', 'date_of_birth', 'gender', 'profile_picture', 'mmt_wallet_balance', 'is_verified')}),
    )

admin.site.register(TravelerProfile)
admin.site.register(SavedCard)
admin.site.register(WishList)
