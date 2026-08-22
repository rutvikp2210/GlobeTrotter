from django.db.models import Sum
from rest_framework import serializers
from .models import Trip, TripStop, Activity, TripBudget


class ActivitySerializer(serializers.ModelSerializer):
    """Full serializer for Activity, used in nested and standalone contexts."""

    class Meta:
        model = Activity
        fields = [
            'id', 'stop', 'name', 'activity_type', 'date',
            'start_time', 'duration_hours', 'estimated_cost', 'description',
        ]
        read_only_fields = ['id']
        extra_kwargs = {
            'stop': {'required': False},  # Set automatically when nested
        }


class TripBudgetSerializer(serializers.ModelSerializer):
    """Serializer for TripBudget with a computed spent/remaining breakdown."""

    spent = serializers.SerializerMethodField()

    class Meta:
        model = TripBudget
        fields = [
            'id', 'trip', 'total_budget',
            'transport_allocation', 'stay_allocation',
            'activities_allocation', 'meals_allocation',
            'spent',
        ]
        read_only_fields = ['id', 'spent']
        extra_kwargs = {
            'trip': {'required': False},
        }

    def get_spent(self, obj):
        """Sum of estimated_cost across all activities in the trip."""
        total = Activity.objects.filter(
            stop__trip=obj.trip,
        ).aggregate(
            total=Sum('estimated_cost'),
        )['total']
        return str(total or '0.00')


class TripStopSerializer(serializers.ModelSerializer):
    """Full serializer for TripStop, nests its activities."""

    activities = ActivitySerializer(many=True, read_only=True)
    activity_count = serializers.IntegerField(
        source='activities.count', read_only=True,
    )

    class Meta:
        model = TripStop
        fields = [
            'id', 'trip', 'city', 'country',
            'arrival_date', 'departure_date', 'order',
            'activities', 'activity_count',
        ]
        read_only_fields = ['id']
        extra_kwargs = {
            'trip': {'required': False},
        }


class TripStopWriteSerializer(serializers.ModelSerializer):
    """Write serializer for TripStop (no nested activities)."""

    class Meta:
        model = TripStop
        fields = [
            'id', 'trip', 'city', 'country',
            'arrival_date', 'departure_date', 'order',
        ]
        read_only_fields = ['id']
        extra_kwargs = {
            'trip': {'required': False},
        }


# ---------------------------------------------------------------------------
# Trip serializers – lightweight list vs. full detail
# ---------------------------------------------------------------------------

class TripListSerializer(serializers.ModelSerializer):
    """Lightweight Trip representation used in list views."""

    stop_count = serializers.IntegerField(
        source='stops.count', read_only=True,
    )
    budget_total = serializers.DecimalField(
        source='budget.total_budget',
        max_digits=12,
        decimal_places=2,
        read_only=True,
        default=None,
    )

    class Meta:
        model = Trip
        fields = [
            'id', 'name', 'start_date', 'end_date',
            'description', 'cover_photo', 'is_public',
            'stop_count', 'budget_total',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class TripDetailSerializer(serializers.ModelSerializer):
    """Full Trip serializer with nested stops, activities, and budget."""

    stops = TripStopSerializer(many=True, read_only=True)
    budget = TripBudgetSerializer(read_only=True)

    class Meta:
        model = Trip
        fields = [
            'id', 'user', 'name', 'start_date', 'end_date',
            'description', 'cover_photo', 'is_public',
            'stops', 'budget',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']


class TripWriteSerializer(serializers.ModelSerializer):
    """Write serializer for Trip (create / update)."""

    class Meta:
        model = Trip
        fields = [
            'id', 'name', 'start_date', 'end_date',
            'description', 'cover_photo', 'is_public',
        ]
        read_only_fields = ['id']

    def validate(self, data):
        start = data.get('start_date', getattr(self.instance, 'start_date', None))
        end = data.get('end_date', getattr(self.instance, 'end_date', None))
        if start and end and end < start:
            raise serializers.ValidationError(
                {'end_date': 'End date must be on or after start date.'},
            )
        return data
