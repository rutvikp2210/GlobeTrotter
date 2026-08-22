from rest_framework import generics, viewsets
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter, SearchFilter
from .models import Hotel, RoomType, HotelAmenity
from .serializers import (HotelListSerializer, HotelDetailSerializer,
                           RoomTypeSerializer, HotelAmenitySerializer)
from .filters import HotelFilter


class HotelSearchView(generics.ListAPIView):
    serializer_class = HotelListSerializer
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = HotelFilter
    search_fields = ['name', 'city', 'state']
    ordering_fields = ['avg_rating', 'star_rating']
    ordering = ['-avg_rating']

    def get_queryset(self):
        return Hotel.objects.filter(is_active=True).prefetch_related('room_types')


class HotelDetailView(generics.RetrieveAPIView):
    queryset = Hotel.objects.filter(is_active=True)
    serializer_class = HotelDetailSerializer
    permission_classes = [AllowAny]


class RoomTypeListView(generics.ListAPIView):
    serializer_class = RoomTypeSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return RoomType.objects.filter(
            hotel_id=self.kwargs['hotel_id'], is_active=True
        ).select_related('hotel')


class AmenityListView(generics.ListAPIView):
    queryset = HotelAmenity.objects.all()
    serializer_class = HotelAmenitySerializer
    permission_classes = [AllowAny]


class PopularDestinationsView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        destinations = [
            {'city': 'Goa', 'image': '', 'starting_price': 1999, 'hotels': 320},
            {'city': 'Mumbai', 'image': '', 'starting_price': 2499, 'hotels': 510},
            {'city': 'Delhi', 'image': '', 'starting_price': 1799, 'hotels': 680},
            {'city': 'Jaipur', 'image': '', 'starting_price': 1299, 'hotels': 280},
            {'city': 'Manali', 'image': '', 'starting_price': 1599, 'hotels': 190},
            {'city': 'Kerala', 'image': '', 'starting_price': 2199, 'hotels': 420},
            {'city': 'Agra', 'image': '', 'starting_price': 999, 'hotels': 150},
            {'city': 'Shimla', 'image': '', 'starting_price': 1399, 'hotels': 220},
        ]
        return Response(destinations)
