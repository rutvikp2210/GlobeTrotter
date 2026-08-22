from django.contrib import admin
from .models import Trip, TripStop, Activity, TripBudget

class TripStopInline(admin.TabularInline):
    model = TripStop
    extra = 1
    fields = ('city', 'country', 'arrival_date', 'departure_date', 'order')
    ordering = ('order', 'arrival_date')

class ActivityInline(admin.TabularInline):
    model = Activity
    extra = 1
    fields = ('name', 'activity_type', 'date', 'start_time', 'duration_hours', 'estimated_cost')
    ordering = ('date', 'start_time')

class TripBudgetInline(admin.StackedInline):
    model = TripBudget
    extra = 0
    max_num = 1

@admin.register(Trip)
class TripAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'start_date', 'end_date', 'is_public', 'created_at')
    list_filter = ('is_public', 'start_date', 'created_at')
    search_fields = ('name', 'description', 'user__email')
    date_hierarchy = 'start_date'
    inlines = [TripStopInline, TripBudgetInline]
    readonly_fields = ('created_at', 'updated_at')

@admin.register(TripStop)
class TripStopAdmin(admin.ModelAdmin):
    list_display = ('city', 'country', 'trip', 'arrival_date', 'departure_date', 'order')
    list_filter = ('country', 'arrival_date')
    search_fields = ('city', 'country', 'trip__name')
    inlines = [ActivityInline]

@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ('name', 'activity_type', 'stop', 'date', 'start_time', 'duration_hours', 'estimated_cost')
    list_filter = ('activity_type', 'date')
    search_fields = ('name', 'description', 'stop__city')

@admin.register(TripBudget)
class TripBudgetAdmin(admin.ModelAdmin):
    list_display = ('trip', 'total_budget', 'transport_allocation', 'stay_allocation', 'activities_allocation', 'meals_allocation')
    list_filter = ('trip__start_date',)
    search_fields = ('trip__name',)
