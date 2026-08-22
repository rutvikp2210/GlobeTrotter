from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.db import transaction
from decimal import Decimal
from .models import Booking, FlightBooking, HotelBooking, TrainBooking, BusBooking, HolidayBooking, PromoCode
from .serializers import (BookingSerializer, CreateFlightBookingSerializer, CreateHotelBookingSerializer,
                           CreateTrainBookingSerializer, CreateBusBookingSerializer,
                           CreateHolidayBookingSerializer, PromoCodeSerializer)
from flights.models import Flight
from hotels.models import Hotel, RoomType
from trains.models import Train, TrainClass
from buses.models import Bus
from holidays.models import HolidayPackage, PackageDeparture


def apply_promo(code_str, amount, booking_type):
    """Returns (discount_amount, promo_obj or None). amount must be Decimal-compatible."""
    if not code_str:
        return Decimal('0'), None
    try:
        now = timezone.now()
        promo = PromoCode.objects.get(
            code__iexact=code_str, is_active=True,
            valid_from__lte=now, valid_to__gte=now
        )
        if promo.applicable_on not in ('ALL', booking_type):
            return Decimal('0'), None
        if Decimal(str(amount)) < promo.min_booking_amount:
            return Decimal('0'), None
        if promo.used_count >= promo.usage_limit:
            return Decimal('0'), None
        if promo.discount_type == 'PERCENT':
            discount = Decimal(str(amount)) * promo.discount_value / 100
            if promo.max_discount:
                discount = min(discount, promo.max_discount)
        else:
            discount = promo.discount_value
        return discount, promo
    except PromoCode.DoesNotExist:
        return Decimal('0'), None


class BookingListView(generics.ListAPIView):
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Booking.objects.filter(user=self.request.user).order_by('-created_at')
        booking_type = self.request.query_params.get('type')
        if booking_type:
            qs = qs.filter(booking_type=booking_type.upper())
        return qs


class BookingDetailView(generics.RetrieveAPIView):
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = 'booking_id'

    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user)


class CreateFlightBookingView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        serializer = CreateFlightBookingSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        flight = get_object_or_404(Flight, id=data['flight_id'], is_active=True)
        num_passengers = len(data['passengers'])

        if flight.available_seats < num_passengers:
            return Response({'error': 'Not enough seats available.'}, status=400)

        base_amount = flight.current_price * num_passengers
        tax = base_amount * Decimal('18') / Decimal('100')
        discount, promo = apply_promo(data.get('promo_code', ''), base_amount, 'FLIGHT')
        final = base_amount + tax - discount

        booking = Booking.objects.create(
            user=request.user, booking_type='FLIGHT',
            total_amount=base_amount, discount_amount=discount,
            tax_amount=tax, final_amount=final,
            promo_code=data.get('promo_code', ''), status='PENDING'
        )
        FlightBooking.objects.create(
            booking=booking, flight=flight,
            passengers=data['passengers'],
            seat_numbers=data.get('seat_numbers', []),
            cabin_class=data['cabin_class']
        )

        flight.available_seats -= num_passengers
        flight.save()

        if promo:
            promo.used_count += 1
            promo.save()

        return Response(BookingSerializer(booking).data, status=status.HTTP_201_CREATED)


class CreateHotelBookingView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        serializer = CreateHotelBookingSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        hotel     = get_object_or_404(Hotel, id=data['hotel_id'], is_active=True)
        room_type = get_object_or_404(RoomType, id=data['room_type_id'], hotel=hotel, is_active=True)

        if room_type.available_rooms < data['rooms']:
            return Response({'error': 'Not enough rooms available.'}, status=400)

        nights = (data['check_out'] - data['check_in']).days
        if nights <= 0:
            return Response({'error': 'Check-out must be after check-in.'}, status=400)

        base_amount = room_type.price_per_night * nights * data['rooms']
        tax = base_amount * Decimal('12') / Decimal('100')
        discount, promo = apply_promo(data.get('promo_code', ''), base_amount, 'HOTEL')
        final = base_amount + tax - discount

        booking = Booking.objects.create(
            user=request.user, booking_type='HOTEL',
            total_amount=base_amount, discount_amount=discount,
            tax_amount=tax, final_amount=final,
            promo_code=data.get('promo_code', ''), status='PENDING'
        )
        HotelBooking.objects.create(
            booking=booking, hotel=hotel, room_type=room_type,
            check_in=data['check_in'], check_out=data['check_out'],
            guests=data['guests'], rooms=data['rooms'],
            guest_details=data.get('guest_details', {}),
            special_requests=data.get('special_requests', '')
        )

        room_type.available_rooms -= data['rooms']
        room_type.save()

        if promo:
            promo.used_count += 1
            promo.save()

        return Response(BookingSerializer(booking).data, status=status.HTTP_201_CREATED)


class CreateTrainBookingView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        serializer = CreateTrainBookingSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        train       = get_object_or_404(Train, id=data['train_id'], is_active=True)
        train_class = get_object_or_404(TrainClass, id=data['train_class_id'], train=train)

        num_passengers = len(data['passengers'])
        if train_class.available_seats < num_passengers:
            return Response({'error': 'Not enough seats.'}, status=400)

        base_amount = train_class.price * num_passengers
        tax = base_amount * Decimal('5') / Decimal('100')
        discount, promo = apply_promo(data.get('promo_code', ''), base_amount, 'TRAIN')
        final = base_amount + tax - discount

        booking = Booking.objects.create(
            user=request.user, booking_type='TRAIN',
            total_amount=base_amount, discount_amount=discount,
            tax_amount=tax, final_amount=final,
            promo_code=data.get('promo_code', ''), status='PENDING'
        )
        TrainBooking.objects.create(
            booking=booking, train=train, train_class=train_class,
            journey_date=data['journey_date'], passengers=data['passengers']
        )

        train_class.available_seats -= num_passengers
        train_class.save()

        if promo:
            promo.used_count += 1
            promo.save()

        return Response(BookingSerializer(booking).data, status=status.HTTP_201_CREATED)


class CreateBusBookingView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        serializer = CreateBusBookingSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        bus = get_object_or_404(Bus, id=data['bus_id'], is_active=True)
        num_passengers = len(data['passengers'])

        if bus.available_seats < num_passengers:
            return Response({'error': 'Not enough seats.'}, status=400)

        base_amount = bus.price * num_passengers
        tax = base_amount * Decimal('5') / Decimal('100')
        discount, promo = apply_promo(data.get('promo_code', ''), base_amount, 'BUS')
        final = base_amount + tax - discount

        booking = Booking.objects.create(
            user=request.user, booking_type='BUS',
            total_amount=base_amount, discount_amount=discount,
            tax_amount=tax, final_amount=final,
            promo_code=data.get('promo_code', ''), status='PENDING'
        )
        BusBooking.objects.create(
            booking=booking, bus=bus,
            journey_date=data['journey_date'],
            passengers=data['passengers'],
            seat_numbers=data['seat_numbers'],
            boarding_point=data['boarding_point'],
            dropping_point=data['dropping_point']
        )

        bus.available_seats -= num_passengers
        bus.save()

        if promo:
            promo.used_count += 1
            promo.save()

        return Response(BookingSerializer(booking).data, status=status.HTTP_201_CREATED)


class CreateHolidayBookingView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        serializer = CreateHolidayBookingSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        package   = get_object_or_404(HolidayPackage, id=data['package_id'], is_active=True)
        departure = get_object_or_404(PackageDeparture, id=data['departure_id'], package=package)

        total_persons = data['num_adults'] + data['num_children']
        if departure.available_slots < total_persons:
            return Response({'error': 'Not enough slots available.'}, status=400)

        base_amount = departure.price_per_person * total_persons
        tax = base_amount * Decimal('5') / Decimal('100')
        discount, promo = apply_promo(data.get('promo_code', ''), base_amount, 'HOLIDAY')
        final = base_amount + tax - discount

        booking = Booking.objects.create(
            user=request.user, booking_type='HOLIDAY',
            total_amount=base_amount, discount_amount=discount,
            tax_amount=tax, final_amount=final,
            promo_code=data.get('promo_code', ''), status='PENDING'
        )
        HolidayBooking.objects.create(
            booking=booking, package=package, departure=departure,
            num_adults=data['num_adults'], num_children=data['num_children'],
            travelers=data['travelers'],
            special_requests=data.get('special_requests', '')
        )

        departure.available_slots -= total_persons
        departure.save()

        if promo:
            promo.used_count += 1
            promo.save()

        return Response(BookingSerializer(booking).data, status=status.HTTP_201_CREATED)


class CancelBookingView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, booking_id):
        booking = get_object_or_404(Booking, booking_id=booking_id, user=request.user)

        if booking.status not in ('PENDING', 'CONFIRMED'):
            return Response({'error': 'Booking cannot be cancelled.'}, status=400)

        reason = request.data.get('reason', '')
        refund = booking.final_amount * Decimal('0.50')

        booking.status = 'CANCELLED'
        booking.cancellation_reason = reason
        booking.refund_amount = refund
        booking.save()

        request.user.mmt_wallet_balance += refund
        request.user.save()

        return Response({
            'message': 'Booking cancelled successfully.',
            'refund_amount': str(refund),
            'wallet_balance': str(request.user.mmt_wallet_balance)
        })


class ValidatePromoCodeView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        code = request.data.get('code', '')
        amount = Decimal(str(request.data.get('amount', 0)))
        booking_type = request.data.get('booking_type', 'ALL')

        discount, promo = apply_promo(code, amount, booking_type)
        if promo:
            return Response({
                'valid': True,
                'discount': str(discount),
                'message': f"Promo applied! You save ₹{discount:.2f}"
            })
        return Response({'valid': False, 'message': 'Invalid or expired promo code.'}, status=400)


class PromoCodeListView(generics.ListAPIView):
    serializer_class = PromoCodeSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        now = timezone.now()
        return PromoCode.objects.filter(is_active=True, valid_from__lte=now, valid_to__gte=now)
