from rest_framework import generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter, SearchFilter
from .models import HolidayPackage, HolidayCategory
from .serializers import (HolidayPackageListSerializer, HolidayPackageDetailSerializer,
                           HolidayCategorySerializer)
import django_filters


class HolidayPackageFilter(django_filters.FilterSet):
    destination = django_filters.CharFilter(field_name='destination', lookup_expr='icontains')
    country = django_filters.CharFilter(field_name='country', lookup_expr='icontains')
    category = django_filters.NumberFilter(field_name='category__id')
    min_price = django_filters.NumberFilter(field_name='price_per_person', lookup_expr='gte')
    max_price = django_filters.NumberFilter(field_name='price_per_person', lookup_expr='lte')
    duration_days = django_filters.NumberFilter()
    includes_flight = django_filters.BooleanFilter()
    is_featured = django_filters.BooleanFilter()

    class Meta:
        model = HolidayPackage
        fields = ['destination', 'country', 'category', 'includes_flight', 'is_featured']


class HolidayPackageListView(generics.ListAPIView):
    serializer_class = HolidayPackageListSerializer
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = HolidayPackageFilter
    search_fields = ['title', 'destination', 'country']
    ordering_fields = ['price_per_person', 'avg_rating', 'duration_days']
    ordering = ['-is_featured', 'price_per_person']

    def get_queryset(self):
        return HolidayPackage.objects.filter(is_active=True).select_related('category')


class HolidayPackageDetailView(generics.RetrieveAPIView):
    queryset = HolidayPackage.objects.filter(is_active=True)
    serializer_class = HolidayPackageDetailSerializer
    permission_classes = [AllowAny]


class HolidayCategoryListView(generics.ListAPIView):
    queryset = HolidayCategory.objects.all()
    serializer_class = HolidayCategorySerializer
    permission_classes = [AllowAny]


class FeaturedPackagesView(generics.ListAPIView):
    serializer_class = HolidayPackageListSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return HolidayPackage.objects.filter(is_active=True, is_featured=True)[:8]
