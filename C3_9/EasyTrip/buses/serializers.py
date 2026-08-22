from rest_framework import serializers
from .models import BusOperator, Bus, BusSeat


class BusOperatorSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusOperator
        fields = '__all__'


class BusSeatSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusSeat
        fields = '__all__'


class BusSerializer(serializers.ModelSerializer):
    operator = BusOperatorSerializer(read_only=True)
    duration = serializers.ReadOnlyField()
    seats = BusSeatSerializer(many=True, read_only=True)

    class Meta:
        model = Bus
        fields = '__all__'


class BusListSerializer(serializers.ModelSerializer):
    operator_name = serializers.CharField(source='operator.name', read_only=True)
    operator_rating = serializers.DecimalField(source='operator.rating', max_digits=3, decimal_places=1, read_only=True)
    duration = serializers.ReadOnlyField()

    class Meta:
        model = Bus
        fields = ['id', 'bus_number', 'operator_name', 'operator_rating', 'bus_type',
                  'origin_city', 'destination_city', 'departure_time', 'arrival_time',
                  'duration', 'available_seats', 'price', 'amenities']
