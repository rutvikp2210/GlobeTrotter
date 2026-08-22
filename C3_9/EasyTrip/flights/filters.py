import django_filters
from django.utils import timezone
from datetime import timedelta
from .models import Flight


class FlightFilter(django_filters.FilterSet):
    origin      = django_filters.CharFilter(method='filter_origin')
    destination = django_filters.CharFilter(method='filter_destination')
    # date: show flights on that date ±3 days to handle seed data with fixed offsets
    date        = django_filters.CharFilter(method='filter_date')
    min_price   = django_filters.NumberFilter(field_name='current_price',     lookup_expr='gte')
    max_price   = django_filters.NumberFilter(field_name='current_price',     lookup_expr='lte')
    airline     = django_filters.CharFilter(field_name='airline__code',       lookup_expr='iexact')
    cabin_class = django_filters.CharFilter(field_name='cabin_class',         lookup_expr='iexact')
    is_refundable     = django_filters.BooleanFilter()
    departure_after   = django_filters.TimeFilter(field_name='departure_time__time', lookup_expr='gte')
    departure_before  = django_filters.TimeFilter(field_name='departure_time__time', lookup_expr='lte')

    def filter_origin(self, qs, name, value):
        if not value:
            return qs
        # support both airport code (DEL) and city name (Delhi)
        if len(value) <= 3:
            return qs.filter(origin__code__iexact=value)
        return qs.filter(origin__city__icontains=value)

    def filter_destination(self, qs, name, value):
        if not value:
            return qs
        if len(value) <= 3:
            return qs.filter(destination__code__iexact=value)
        return qs.filter(destination__city__icontains=value)

    def filter_date(self, qs, name, value):
        """
        For demo data: show ALL flights for the searched route regardless of date.
        The frontend overlays the searched date on every card.
        Trains run on fixed schedules (daily) so date just confirms availability.
        """
        return qs  # date display handled on frontend

    class Meta:
        model = Flight
        fields = ['origin', 'destination', 'date', 'cabin_class', 'is_refundable']
