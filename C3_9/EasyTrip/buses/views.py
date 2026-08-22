import django_filters
from datetime import timedelta
from rest_framework import generics
from rest_framework.permissions import AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter
from .models import Bus, BusSeat
from .serializers import BusListSerializer, BusSerializer, BusSeatSerializer


class BusFilter(django_filters.FilterSet):
    # origin/destination handled in get_queryset for smart fallback
    date        = django_filters.CharFilter(method='filter_date')
    bus_type    = django_filters.CharFilter(field_name='bus_type', lookup_expr='iexact')
    min_price   = django_filters.NumberFilter(field_name='price',  lookup_expr='gte')
    max_price   = django_filters.NumberFilter(field_name='price',  lookup_expr='lte')

    def filter_date(self, qs, name, value):
        """Wide window so demo seed data (past dates) still shows results."""
        if not value:
            return qs
        try:
            from django.utils.dateparse import parse_date
            target = parse_date(value)
            if not target:
                return qs
            window_start = target - timedelta(days=30)
            window_end   = target + timedelta(days=60)
            filtered = qs.filter(
                departure_time__date__gte=window_start,
                departure_time__date__lte=window_end,
            )
            if not filtered.exists():
                return qs  # demo fallback — show all
            return filtered
        except Exception:
            return qs

    class Meta:
        model = Bus
        fields = ['date', 'bus_type']


class BusSearchView(generics.ListAPIView):
    serializer_class = BusListSerializer
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_class = BusFilter
    ordering_fields = ['price', 'departure_time']
    ordering = ['price']

    def get_queryset(self):
        qs = Bus.objects.filter(is_active=True).select_related('operator')
        origin      = self.request.query_params.get('origin', '').strip()
        destination = self.request.query_params.get('destination', '').strip()

        if origin and destination:
            exact = qs.filter(
                origin_city__icontains=origin,
                destination_city__icontains=destination,
            )
            if exact.exists():
                return exact
            # No exact route — show all buses from that origin
            from_origin = qs.filter(origin_city__icontains=origin)
            if from_origin.exists():
                return from_origin
            # Last resort: all buses
            return qs
        elif origin:
            return qs.filter(origin_city__icontains=origin)
        elif destination:
            return qs.filter(destination_city__icontains=destination)
        return qs


class BusDetailView(generics.RetrieveAPIView):
    queryset = Bus.objects.filter(is_active=True)
    serializer_class = BusSerializer
    permission_classes = [AllowAny]


class BusSeatsView(generics.ListAPIView):
    serializer_class = BusSeatSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return BusSeat.objects.filter(bus_id=self.kwargs['bus_id'])
