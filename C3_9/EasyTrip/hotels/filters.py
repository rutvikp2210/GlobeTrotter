import django_filters
from .models import Hotel


class HotelFilter(django_filters.FilterSet):
    city = django_filters.CharFilter(field_name='city', lookup_expr='icontains')
    min_price = django_filters.NumberFilter(method='filter_min_price')
    max_price = django_filters.NumberFilter(method='filter_max_price')
    star_rating = django_filters.NumberFilter()
    star_rating__gte = django_filters.NumberFilter(field_name='star_rating', lookup_expr='gte')
    property_type = django_filters.CharFilter(field_name='property_type', lookup_expr='iexact')
    amenity = django_filters.CharFilter(method='filter_amenity')

    class Meta:
        model = Hotel
        fields = ['city', 'star_rating', 'property_type']

    def filter_min_price(self, queryset, name, value):
        return queryset.filter(room_types__price_per_night__gte=value).distinct()

    def filter_max_price(self, queryset, name, value):
        return queryset.filter(room_types__price_per_night__lte=value).distinct()

    def filter_amenity(self, queryset, name, value):
        return queryset.filter(amenities__name__icontains=value).distinct()
