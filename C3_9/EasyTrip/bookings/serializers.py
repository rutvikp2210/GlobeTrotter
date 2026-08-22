from rest_framework import serializers
from .models import (Booking, FlightBooking, HotelBooking, TrainBooking,
                     BusBooking, HolidayBooking, PromoCode)


class FlightBookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = FlightBooking
        exclude = ['booking']


class HotelBookingSerializer(serializers.ModelSerializer):
    nights = serializers.ReadOnlyField()

    class Meta:
        model = HotelBooking
        exclude = ['booking']


class TrainBookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = TrainBooking
        exclude = ['booking']


class BusBookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusBooking
        exclude = ['booking']


class HolidayBookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = HolidayBooking
        exclude = ['booking']


class BookingSerializer(serializers.ModelSerializer):
    flight_booking = FlightBookingSerializer(read_only=True)
    hotel_booking = HotelBookingSerializer(read_only=True)
    train_booking = TrainBookingSerializer(read_only=True)
    bus_booking = BusBookingSerializer(read_only=True)
    holiday_booking = HolidayBookingSerializer(read_only=True)

    class Meta:
        model = Booking
        fields = '__all__'
        read_only_fields = ['booking_id', 'user', 'status', 'created_at', 'updated_at']


class CreateFlightBookingSerializer(serializers.Serializer):
    flight_id = serializers.IntegerField()
    passengers = serializers.ListField(child=serializers.DictField())
    seat_numbers = serializers.ListField(child=serializers.CharField(), required=False)
    cabin_class = serializers.CharField(default='ECONOMY')
    promo_code = serializers.CharField(required=False, allow_blank=True)


class CreateHotelBookingSerializer(serializers.Serializer):
    hotel_id = serializers.IntegerField()
    room_type_id = serializers.IntegerField()
    check_in = serializers.DateField()
    check_out = serializers.DateField()
    guests = serializers.IntegerField(default=1)
    rooms = serializers.IntegerField(default=1)
    guest_details = serializers.DictField(required=False)
    special_requests = serializers.CharField(required=False, allow_blank=True)
    promo_code = serializers.CharField(required=False, allow_blank=True)

    def validate(self, data):
        if data['check_in'] >= data['check_out']:
            raise serializers.ValidationError("Check-out must be after check-in.")
        return data


class CreateTrainBookingSerializer(serializers.Serializer):
    train_id = serializers.IntegerField()
    train_class_id = serializers.IntegerField()
    journey_date = serializers.DateField()
    passengers = serializers.ListField(child=serializers.DictField())
    promo_code = serializers.CharField(required=False, allow_blank=True)


class CreateBusBookingSerializer(serializers.Serializer):
    bus_id = serializers.IntegerField()
    journey_date = serializers.DateField()
    passengers = serializers.ListField(child=serializers.DictField())
    seat_numbers = serializers.ListField(child=serializers.CharField())
    boarding_point = serializers.CharField()
    dropping_point = serializers.CharField()
    promo_code = serializers.CharField(required=False, allow_blank=True)


class CreateHolidayBookingSerializer(serializers.Serializer):
    package_id = serializers.IntegerField()
    departure_id = serializers.IntegerField()
    num_adults = serializers.IntegerField(default=2)
    num_children = serializers.IntegerField(default=0)
    travelers = serializers.ListField(child=serializers.DictField())
    special_requests = serializers.CharField(required=False, allow_blank=True)
    promo_code = serializers.CharField(required=False, allow_blank=True)


class PromoCodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = PromoCode
        fields = ['id', 'code', 'description', 'discount_type', 'discount_value',
                  'max_discount', 'min_booking_amount', 'valid_from', 'valid_to',
                  'usage_limit', 'used_count', 'applicable_on', 'is_active']
