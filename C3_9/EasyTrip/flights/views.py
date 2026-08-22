from rest_framework import generics, viewsets, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter
from django.db.models import Q
from .models import Airport, Airline, Flight, FlightSeat, FlightSearchHistory
from .serializers import AirportSerializer, AirlineSerializer, FlightSerializer, FlightListSerializer, FlightSeatSerializer
from .filters import FlightFilter


class AirportListView(generics.ListAPIView):
    queryset = Airport.objects.all()
    serializer_class = AirportSerializer
    permission_classes = [AllowAny]
    search_fields = ['code', 'name', 'city']


class AirlineListView(generics.ListAPIView):
    queryset = Airline.objects.filter(is_active=True)
    serializer_class = AirlineSerializer
    permission_classes = [AllowAny]


class FlightSearchView(generics.ListAPIView):
    serializer_class = FlightListSerializer
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_class = FlightFilter
    # duration is a @property — cannot order by it in DB; removed from ordering_fields
    ordering_fields = ['current_price', 'departure_time', 'arrival_time']
    ordering = ['current_price']

    def get_queryset(self):
        qs = Flight.objects.filter(
            is_active=True
        ).select_related('airline', 'origin', 'destination')

        origin      = self.request.query_params.get('origin', '').strip()
        destination = self.request.query_params.get('destination', '').strip()
        date        = self.request.query_params.get('date', '')

        # Log search history
        if self.request.user.is_authenticated and origin and destination and date:
            try:
                FlightSearchHistory.objects.create(
                    user=self.request.user,
                    origin=Airport.objects.filter(code__iexact=origin).first(),
                    destination=Airport.objects.filter(code__iexact=destination).first(),
                    travel_date=date,
                )
            except Exception:
                pass

        if origin and destination:
            orig_filter = Q(origin__code__iexact=origin) if len(origin) <= 3 else Q(origin__city__icontains=origin)
            dest_filter = Q(destination__code__iexact=destination) if len(destination) <= 3 else Q(destination__city__icontains=destination)
            exact = qs.filter(orig_filter & dest_filter)
            if exact.exists():
                return exact
            # Fallback: any flight from that origin
            from_orig = qs.filter(orig_filter)
            return from_orig if from_orig.exists() else qs

        return qs


class FlightDetailView(generics.RetrieveAPIView):
    queryset = Flight.objects.filter(is_active=True)
    serializer_class = FlightSerializer
    permission_classes = [AllowAny]


class FlightSeatsView(generics.ListAPIView):
    serializer_class = FlightSeatSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return FlightSeat.objects.filter(flight_id=self.kwargs['flight_id'])


class PopularRoutesView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        routes = [
            {'from': 'Delhi', 'to': 'Mumbai', 'from_code': 'DEL', 'to_code': 'BOM', 'starting_price': 2499},
            {'from': 'Mumbai', 'to': 'Bangalore', 'from_code': 'BOM', 'to_code': 'BLR', 'starting_price': 1999},
            {'from': 'Delhi', 'to': 'Goa', 'from_code': 'DEL', 'to_code': 'GOI', 'starting_price': 3499},
            {'from': 'Chennai', 'to': 'Hyderabad', 'from_code': 'MAA', 'to_code': 'HYD', 'starting_price': 1599},
            {'from': 'Kolkata', 'to': 'Delhi', 'from_code': 'CCU', 'to_code': 'DEL', 'starting_price': 2799},
            {'from': 'Bangalore', 'to': 'Goa', 'from_code': 'BLR', 'to_code': 'GOI', 'starting_price': 2299},
        ]
        return Response(routes)
