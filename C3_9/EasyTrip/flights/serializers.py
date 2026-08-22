from rest_framework import serializers
from .models import Airport, Airline, Flight, FlightSeat


class AirportSerializer(serializers.ModelSerializer):
    class Meta:
        model = Airport
        fields = '__all__'


class AirlineSerializer(serializers.ModelSerializer):
    class Meta:
        model = Airline
        fields = '__all__'


class FlightSeatSerializer(serializers.ModelSerializer):
    class Meta:
        model = FlightSeat
        fields = '__all__'


class FlightSerializer(serializers.ModelSerializer):
    airline = AirlineSerializer(read_only=True)
    origin = AirportSerializer(read_only=True)
    destination = AirportSerializer(read_only=True)
    duration = serializers.ReadOnlyField()

    class Meta:
        model = Flight
        fields = '__all__'


class FlightListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for search results"""
    airline_name = serializers.CharField(source='airline.name', read_only=True)
    airline_code = serializers.CharField(source='airline.code', read_only=True)
    airline_logo = serializers.ImageField(source='airline.logo', read_only=True)
    origin_code = serializers.CharField(source='origin.code', read_only=True)
    origin_city = serializers.CharField(source='origin.city', read_only=True)
    destination_code = serializers.CharField(source='destination.code', read_only=True)
    destination_city = serializers.CharField(source='destination.city', read_only=True)
    duration = serializers.ReadOnlyField()

    class Meta:
        model = Flight
        fields = ['id', 'flight_number', 'airline_name', 'airline_code', 'airline_logo',
                  'origin_code', 'origin_city', 'destination_code', 'destination_city',
                  'departure_time', 'arrival_time', 'duration', 'current_price',
                  'available_seats', 'cabin_class', 'is_refundable', 'baggage_allowance', 'meal_included']
