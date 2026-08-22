from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from .models import Trip, TripStop, Activity, TripBudget
from .serializers import (
    TripListSerializer,
    TripDetailSerializer,
    TripWriteSerializer,
    TripStopSerializer,
    TripStopWriteSerializer,
    ActivitySerializer,
    TripBudgetSerializer,
)


# ---------------------------------------------------------------------------
# Trip
# ---------------------------------------------------------------------------

class TripViewSet(viewsets.ModelViewSet):
    """
    CRUD for Trips belonging to the authenticated user.

    list   -> TripListSerializer   (lightweight)
    detail -> TripDetailSerializer (full nested data)
    create / update -> TripWriteSerializer
    """

    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return (
            Trip.objects
            .filter(user=self.request.user)
            .select_related('budget')
            .prefetch_related('stops__activities')
            .order_by('-created_at')
        )

    def get_serializer_class(self):
        if self.action == 'list':
            return TripListSerializer
        if self.action in ('create', 'update', 'partial_update'):
            return TripWriteSerializer
        return TripDetailSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    # ------------------------------------------------------------------
    # Public / shared trips – no authentication required
    # ------------------------------------------------------------------
    @action(
        detail=False,
        methods=['get'],
        permission_classes=[permissions.AllowAny],
        url_path='shared',
    )
    def shared(self, request):
        """Return all public trips (viewable without authentication)."""
        queryset = (
            Trip.objects
            .filter(is_public=True)
            .select_related('budget')
            .prefetch_related('stops__activities')
            .order_by('-created_at')
        )
        serializer = TripListSerializer(queryset, many=True, context={'request': request})
        return Response(serializer.data)

    @action(
        detail=True,
        methods=['get'],
        permission_classes=[permissions.AllowAny],
        url_path='shared-detail',
    )
    def shared_detail(self, request, pk=None):
        """Return detail of a single public trip (no auth required)."""
        trip = get_object_or_404(Trip, pk=pk, is_public=True)
        serializer = TripDetailSerializer(trip, context={'request': request})
        return Response(serializer.data)


# ---------------------------------------------------------------------------
# TripStop (nested under a Trip)
# ---------------------------------------------------------------------------

class TripStopViewSet(viewsets.ModelViewSet):
    """
    CRUD for stops within a specific trip.

    URL pattern expects `trip_pk` from the router.
    """

    permission_classes = [permissions.IsAuthenticated]

    def get_trip(self):
        return get_object_or_404(
            Trip, pk=self.kwargs['trip_pk'], user=self.request.user,
        )

    def get_queryset(self):
        return (
            TripStop.objects
            .filter(trip__id=self.kwargs['trip_pk'], trip__user=self.request.user)
            .prefetch_related('activities')
        )

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return TripStopWriteSerializer
        return TripStopSerializer

    def perform_create(self, serializer):
        trip = self.get_trip()
        serializer.save(trip=trip)


# ---------------------------------------------------------------------------
# Activity (nested under a TripStop)
# ---------------------------------------------------------------------------

class ActivityViewSet(viewsets.ModelViewSet):
    """
    CRUD for activities within a specific stop.

    URL pattern expects `trip_pk` and `stop_pk` from the router.
    """

    permission_classes = [permissions.IsAuthenticated]
    serializer_class = ActivitySerializer

    def get_stop(self):
        return get_object_or_404(
            TripStop,
            pk=self.kwargs['stop_pk'],
            trip__id=self.kwargs['trip_pk'],
            trip__user=self.request.user,
        )

    def get_queryset(self):
        return Activity.objects.filter(
            stop__id=self.kwargs['stop_pk'],
            stop__trip__id=self.kwargs['trip_pk'],
            stop__trip__user=self.request.user,
        )

    def perform_create(self, serializer):
        stop = self.get_stop()
        serializer.save(stop=stop)


# ---------------------------------------------------------------------------
# TripBudget (one-to-one with Trip)
# ---------------------------------------------------------------------------

class TripBudgetViewSet(viewsets.GenericViewSet,
                        viewsets.mixins.RetrieveModelMixin,
                        viewsets.mixins.UpdateModelMixin):
    """
    Retrieve or update the budget for a specific trip.

    The budget object is accessed via its trip's PK, so the lookup
    field is `trip__id` mapped from the URL's `trip_pk`.
    """

    permission_classes = [permissions.IsAuthenticated]
    serializer_class = TripBudgetSerializer

    def get_queryset(self):
        return TripBudget.objects.filter(trip__user=self.request.user)

    def get_object(self):
        trip = get_object_or_404(
            Trip, pk=self.kwargs['trip_pk'], user=self.request.user,
        )
        obj, _created = TripBudget.objects.get_or_create(trip=trip)
        self.check_object_permissions(self.request, obj)
        return obj
