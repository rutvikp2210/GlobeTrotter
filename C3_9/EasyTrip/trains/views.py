from rest_framework import generics
from rest_framework.permissions import AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter
from .models import TrainStation, Train
from .serializers import TrainStationSerializer, TrainListSerializer, TrainSerializer
import django_filters


class TrainFilter(django_filters.FilterSet):
    origin      = django_filters.CharFilter(method='filter_origin')
    destination = django_filters.CharFilter(method='filter_destination')
    train_type  = django_filters.CharFilter(field_name='train_type', lookup_expr='iexact')

    def filter_origin(self, qs, name, value):
        # support both station code (NDLS) and city name (Delhi)
        # Also match any station in that city
        return qs.filter(
            origin__code__iexact=value
        ) | qs.filter(origin__city__icontains=value)

    def filter_destination(self, qs, name, value):
        return qs.filter(
            destination__code__iexact=value
        ) | qs.filter(destination__city__icontains=value)

    class Meta:
        model = Train
        fields = ['origin', 'destination', 'train_type']


class TrainStationListView(generics.ListAPIView):
    queryset = TrainStation.objects.all()
    serializer_class = TrainStationSerializer
    permission_classes = [AllowAny]
    filter_backends = [SearchFilter]
    search_fields = ['code', 'name', 'city']


class TrainSearchView(generics.ListAPIView):
    serializer_class = TrainListSerializer
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend]
    filterset_class = TrainFilter

    def get_queryset(self):
        qs = Train.objects.filter(is_active=True).select_related('origin', 'destination').prefetch_related('classes')
        origin      = self.request.query_params.get('origin', '').strip()
        destination = self.request.query_params.get('destination', '').strip()

        if origin and destination:
            # Match by code OR city name
            from django.db.models import Q
            orig_q = Q(origin__code__iexact=origin) | Q(origin__city__icontains=origin)
            dest_q = Q(destination__code__iexact=destination) | Q(destination__city__icontains=destination)
            exact = qs.filter(orig_q & dest_q)
            if exact.exists():
                return exact
            # Fallback: just from origin city/code
            from_orig = qs.filter(orig_q)
            return from_orig if from_orig.exists() else qs
        elif origin:
            from django.db.models import Q
            return qs.filter(Q(origin__code__iexact=origin) | Q(origin__city__icontains=origin))
        elif destination:
            from django.db.models import Q
            return qs.filter(Q(destination__code__iexact=destination) | Q(destination__city__icontains=destination))
        return qs


class TrainDetailView(generics.RetrieveAPIView):
    queryset = Train.objects.filter(is_active=True)
    serializer_class = TrainSerializer
    permission_classes = [AllowAny]
