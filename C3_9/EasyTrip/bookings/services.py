from decimal import Decimal

from django.db import transaction

from flights.models import Flight
from hotels.models import RoomType
from trains.models import TrainClass
from buses.models import Bus
from holidays.models import PackageDeparture

from .models import Booking


class BookingError(Exception):
    """Raised for cancellation failures that should be shown to the user."""


def _release_inventory(booking):
    if booking.booking_type == 'FLIGHT' and hasattr(booking, 'flight_detail'):
        fb = booking.flight_detail
        flight = Flight.objects.select_for_update().get(pk=fb.flight_id)
        flight.available_seats += len(fb.passengers)
        flight.save(update_fields=['available_seats'])

    elif booking.booking_type == 'HOTEL' and hasattr(booking, 'hotel_detail'):
        hb = booking.hotel_detail
        room_type = RoomType.objects.select_for_update().get(pk=hb.room_type_id)
        room_type.available_rooms += hb.rooms
        room_type.save(update_fields=['available_rooms'])

    elif booking.booking_type == 'TRAIN' and hasattr(booking, 'train_detail'):
        tb = booking.train_detail
        train_class = TrainClass.objects.select_for_update().get(pk=tb.train_class_id)
        train_class.available_seats += len(tb.passengers)
        train_class.save(update_fields=['available_seats'])

    elif booking.booking_type == 'BUS' and hasattr(booking, 'bus_detail'):
        bb = booking.bus_detail
        bus = Bus.objects.select_for_update().get(pk=bb.bus_id)
        bus.available_seats += len(bb.passengers)
        bus.save(update_fields=['available_seats'])

    elif booking.booking_type == 'HOLIDAY' and hasattr(booking, 'holiday_detail'):
        hd = booking.holiday_detail
        if hd.departure_id:
            departure = PackageDeparture.objects.select_for_update().get(pk=hd.departure_id)
            departure.available_slots += hd.num_adults + hd.num_children
            departure.save(update_fields=['available_slots'])


def _calculate_refund(booking):
    """Flat cancellation policy: full refund minus a 10% fee, never more
    than what was actually paid. Each vertical's own date semantics
    (e.g. time-to-departure slabs) can be layered in later without
    changing the call sites below."""
    cancellation_fee_percent = Decimal('10')
    fee = (booking.final_amount * cancellation_fee_percent / Decimal('100')).quantize(Decimal('0.01'))
    return max(booking.final_amount - fee, Decimal('0.00'))


@transaction.atomic
def cancel_booking(booking: Booking, reason: str = ''):
    """Cancels a PENDING or CONFIRMED booking: releases held inventory,
    computes the refund (if it was paid), flips status, and triggers the
    actual refund payment. Shared by the DRF API view and the
    server-rendered frontend so there is exactly one cancellation code path."""
    booking = Booking.objects.select_for_update().get(pk=booking.pk)

    if booking.status not in ('PENDING', 'CONFIRMED'):
        raise BookingError(f'Booking is already {booking.status.lower()} and cannot be cancelled.')

    _release_inventory(booking)

    refund_amount = Decimal('0.00')
    if booking.status == 'CONFIRMED':
        refund_amount = _calculate_refund(booking)

    booking.status = 'CANCELLED'
    booking.cancellation_reason = reason
    booking.refund_amount = refund_amount
    booking.save()

    if refund_amount > 0:
        from payments.services import process_refund
        process_refund(booking, refund_amount)

    try:
        from notifications.services import notify_booking_cancelled
        notify_booking_cancelled(booking)
    except Exception:
        pass

    return booking
