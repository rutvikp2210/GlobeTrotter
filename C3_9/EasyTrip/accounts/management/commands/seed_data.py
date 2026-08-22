"""
python manage.py seed_data

Populates airports, airlines, flights, hotels, train stations, trains,
bus operators, buses, holiday categories/packages, and promo codes.
"""
from datetime import timedelta, time as dtime

from django.core.management.base import BaseCommand
from django.utils import timezone

from flights.models import Airline, Airport, Flight, FlightSeat
from hotels.models import Hotel, RoomType, HotelAmenity
from trains.models import TrainStation, Train, TrainClass
from buses.models import BusOperator, Bus, BusSeat
from holidays.models import HolidayCategory, HolidayPackage, PackageDeparture
from bookings.models import PromoCode


class Command(BaseCommand):
    help = 'Seed the database with demo data.'

    def handle(self, *args, **options):
        now = timezone.now()
        self._seed_flights(now)
        self._seed_hotels()
        self._seed_trains()
        self._seed_buses(now)
        self._seed_holidays(now)
        self._seed_promos(now)
        # Refresh all departure times to be in the future
        self._refresh_departure_times(now)
        self.stdout.write(self.style.SUCCESS('Seed data created successfully.'))

    def _refresh_departure_times(self, now):
        """
        Spread all buses and flights across the next 60 days so that ANY
        date a user searches will find results.  Each record gets a unique
        future date based on its pk, cycling through days 1-60.
        """
        from flights.models import Flight
        from buses.models import Bus

        flights = list(Flight.objects.all())
        for f in flights:
            diff        = f.arrival_time - f.departure_time   # preserve duration
            day_offset  = (f.pk % 60) + 1                    # day 1..60
            hour_offset = f.pk % 18                           # hour 0..17
            f.departure_time  = now.replace(hour=hour_offset, minute=(f.pk*7)%60, second=0, microsecond=0) + timedelta(days=day_offset)
            f.arrival_time    = f.departure_time + diff
            f.available_seats = max(f.available_seats, 20)
        Flight.objects.bulk_update(flights, ['departure_time', 'arrival_time', 'available_seats'])

        # Also create duplicate flights for peak dates so every day has data
        # (just update existing — duplicating records keeps DB clean)
        buses = list(Bus.objects.all())
        for b in buses:
            diff        = b.arrival_time - b.departure_time
            day_offset  = (b.pk % 60) + 1
            hour_offset = 6 + (b.pk % 16)                    # hour 6..21
            b.departure_time  = now.replace(hour=hour_offset, minute=(b.pk*11)%60, second=0, microsecond=0) + timedelta(days=day_offset)
            b.arrival_time    = b.departure_time + diff
            b.available_seats = max(b.available_seats, 10)
        Bus.objects.bulk_update(buses, ['departure_time', 'arrival_time', 'available_seats'])

        self.stdout.write(f'  ↻ {len(flights)} flights and {len(buses)} buses spread across next 60 days.')

    # ------------------------------------------------------------------ #
    #  FLIGHTS                                                             #
    # ------------------------------------------------------------------ #
    def _seed_flights(self, now):
        # Airlines
        ai,  _ = Airline.objects.get_or_create(code='AI',  defaults={'name': 'Air India'})
        ind, _ = Airline.objects.get_or_create(code='6E',  defaults={'name': 'IndiGo'})
        sg,  _ = Airline.objects.get_or_create(code='SG',  defaults={'name': 'SpiceJet'})
        uk,  _ = Airline.objects.get_or_create(code='UK',  defaults={'name': 'Vistara'})
        g8,  _ = Airline.objects.get_or_create(code='G8',  defaults={'name': 'Go First'})
        ix,  _ = Airline.objects.get_or_create(code='IX',  defaults={'name': 'Air Asia India'})

        # Airports
        def ap(code, name, city, state):
            a, _ = Airport.objects.get_or_create(code=code, defaults={
                'name': name, 'city': city, 'state': state, 'country': 'India'})
            return a

        DEL = ap('DEL', 'Indira Gandhi International Airport',          'Delhi',     'Delhi')
        BOM = ap('BOM', 'Chhatrapati Shivaji Maharaj Intl Airport',     'Mumbai',    'Maharashtra')
        BLR = ap('BLR', 'Kempegowda International Airport',             'Bangalore', 'Karnataka')
        MAA = ap('MAA', 'Chennai International Airport',                'Chennai',   'Tamil Nadu')
        CCU = ap('CCU', 'Netaji Subhas Chandra Bose Intl Airport',      'Kolkata',   'West Bengal')
        HYD = ap('HYD', 'Rajiv Gandhi International Airport',           'Hyderabad', 'Telangana')
        GOI = ap('GOI', 'Goa International Airport',                    'Goa',       'Goa')
        JAI = ap('JAI', 'Jaipur International Airport',                 'Jaipur',    'Rajasthan')
        AMD = ap('AMD', 'Sardar Vallabhbhai Patel Intl Airport',        'Ahmedabad', 'Gujarat')
        PNQ = ap('PNQ', 'Pune Airport',                                 'Pune',      'Maharashtra')
        COK = ap('COK', 'Cochin International Airport',                 'Kochi',     'Kerala')
        IXC = ap('IXC', 'Shaheed Bhagat Singh International Airport',  'Chandigarh','Punjab')

        # Helper to create a flight + seats
        def fl(num, airline, orig, dest, dep_days, dep_h, dur_h, dur_m,
               cabin, seats, base, curr, refund, baggage, meal):
            f, created = Flight.objects.get_or_create(
                flight_number=num, airline=airline, origin=orig, destination=dest,
                defaults={
                    'departure_time': now + timedelta(days=dep_days, hours=dep_h),
                    'arrival_time':   now + timedelta(days=dep_days, hours=dep_h+dur_h, minutes=dur_m),
                    'cabin_class': cabin, 'total_seats': seats, 'available_seats': seats,
                    'base_price': base, 'current_price': curr, 'is_refundable': refund,
                    'baggage_allowance': baggage, 'meal_included': meal,
                },
            )
            if created:
                for i in range(1, min(31, seats+1)):
                    FlightSeat.objects.create(flight=f, seat_number=f"{i}A",
                                             seat_type='WINDOW', extra_charge=200)

        # DEL <-> BOM
        fl('AI101',  ai,  DEL, BOM,  1,  6, 2, 15, 'ECONOMY',  180, 4500, 4999, True,  '15kg', True)
        fl('AI103',  ai,  DEL, BOM,  2, 14, 2, 20, 'BUSINESS', 180, 9000, 9999, True,  '25kg', True)
        fl('6E202',  ind, DEL, BOM,  1, 10, 2, 10, 'ECONOMY',  186, 3800, 4200, False, '15kg', False)
        fl('6E204',  ind, DEL, BOM,  3,  7, 2, 15, 'ECONOMY',  186, 3600, 3999, False, '15kg', False)
        fl('SG501',  sg,  DEL, BOM,  2,  9, 2, 25, 'ECONOMY',  168, 3200, 3599, False, '15kg', False)
        fl('UK901',  uk,  DEL, BOM,  1, 16, 2, 10, 'ECONOMY',  168, 4200, 4799, True,  '20kg', True)
        fl('AI102',  ai,  BOM, DEL,  1,  8, 2, 15, 'ECONOMY',  180, 4500, 4999, True,  '15kg', True)
        fl('6E203',  ind, BOM, DEL,  2, 12, 2, 10, 'ECONOMY',  186, 3800, 4100, False, '15kg', False)

        # DEL <-> BLR
        fl('AI201',  ai,  DEL, BLR,  1,  7, 2, 45, 'ECONOMY',  180, 5200, 5799, True,  '15kg', True)
        fl('6E301',  ind, DEL, BLR,  2, 11, 2, 50, 'ECONOMY',  186, 4100, 4599, False, '15kg', False)
        fl('SG601',  sg,  DEL, BLR,  3,  6, 2, 55, 'ECONOMY',  168, 3900, 4299, False, '15kg', False)
        fl('UK801',  uk,  DEL, BLR,  1, 15, 2, 45, 'BUSINESS', 168, 9500,10499, True,  '25kg', True)
        fl('AI202',  ai,  BLR, DEL,  2,  9, 2, 45, 'ECONOMY',  180, 5200, 5799, True,  '15kg', True)
        fl('6E302',  ind, BLR, DEL,  1, 13, 2, 50, 'ECONOMY',  186, 4100, 4499, False, '15kg', False)

        # DEL <-> MAA
        fl('AI301',  ai,  DEL, MAA,  1,  8, 3,  0, 'ECONOMY',  180, 5500, 6099, True,  '15kg', True)
        fl('6E401',  ind, DEL, MAA,  2, 10, 3, 10, 'ECONOMY',  186, 4300, 4799, False, '15kg', False)
        fl('SG701',  sg,  DEL, MAA,  3,  7, 3, 15, 'ECONOMY',  168, 4000, 4499, False, '15kg', False)

        # DEL <-> GOI
        fl('AI401',  ai,  DEL, GOI,  1,  9, 2, 30, 'ECONOMY',  180, 5800, 6399, True,  '15kg', True)
        fl('6E501',  ind, DEL, GOI,  2, 12, 2, 35, 'ECONOMY',  186, 4500, 4999, False, '15kg', False)
        fl('G8101',  g8,  DEL, GOI,  3,  8, 2, 40, 'ECONOMY',  168, 3800, 4199, False, '15kg', False)
        fl('IX201',  ix,  DEL, GOI,  1, 14, 2, 30, 'ECONOMY',  180, 3600, 3999, False, '15kg', False)

        # BOM <-> BLR
        fl('AI501',  ai,  BOM, BLR,  1,  7, 1, 20, 'ECONOMY',  180, 3200, 3599, True,  '15kg', True)
        fl('6E601',  ind, BOM, BLR,  2, 11, 1, 25, 'ECONOMY',  186, 2800, 3199, False, '15kg', False)
        fl('SG801',  sg,  BOM, BLR,  1, 15, 1, 20, 'ECONOMY',  168, 2500, 2899, False, '15kg', False)
        fl('AI502',  ai,  BLR, BOM,  2,  8, 1, 20, 'ECONOMY',  180, 3200, 3599, True,  '15kg', True)

        # BOM <-> COK
        fl('AI601',  ai,  BOM, COK,  1,  6, 1, 45, 'ECONOMY',  180, 3800, 4299, True,  '15kg', True)
        fl('6E701',  ind, BOM, COK,  2, 10, 1, 50, 'ECONOMY',  186, 3100, 3499, False, '15kg', False)

        # DEL <-> CCU
        fl('AI701',  ai,  DEL, CCU,  1,  8, 2, 20, 'ECONOMY',  180, 4800, 5399, True,  '15kg', True)
        fl('6E801',  ind, DEL, CCU,  2, 12, 2, 25, 'ECONOMY',  186, 3900, 4299, False, '15kg', False)

        # DEL <-> HYD
        fl('AI801',  ai,  DEL, HYD,  1,  9, 2, 10, 'ECONOMY',  180, 4600, 5199, True,  '15kg', True)
        fl('UK101',  uk,  DEL, HYD,  2, 13, 2, 15, 'ECONOMY',  168, 4200, 4699, True,  '20kg', True)

        # DEL <-> JAI (short hop)
        fl('6E901',  ind, DEL, JAI,  1, 10, 0, 55, 'ECONOMY',  186, 1800, 1999, False, '15kg', False)
        fl('SG901',  sg,  DEL, JAI,  2,  8, 0, 55, 'ECONOMY',  168, 1600, 1799, False, '15kg', False)

        # BOM <-> HYD
        fl('AI901',  ai,  BOM, HYD,  1,  7, 1, 25, 'ECONOMY',  180, 3400, 3799, True,  '15kg', True)
        fl('6E111',  ind, BOM, HYD,  2, 11, 1, 30, 'ECONOMY',  186, 2900, 3299, False, '15kg', False)

        # CCU <-> BLR
        fl('AI111',  ai,  CCU, BLR,  1,  8, 2, 30, 'ECONOMY',  180, 4900, 5499, True,  '15kg', True)
        fl('6E112',  ind, CCU, BLR,  2, 12, 2, 35, 'ECONOMY',  186, 4000, 4499, False, '15kg', False)

        # BLR <-> HYD
        fl('AI211',  ai,  BLR, HYD,  1,  7, 1,  5, 'ECONOMY',  180, 2800, 3199, True,  '15kg', True)
        fl('6E311',  ind, BLR, HYD,  2, 11, 1, 10, 'ECONOMY',  186, 2200, 2599, False, '15kg', False)
        fl('SG411',  sg,  HYD, BLR,  1,  9, 1,  5, 'ECONOMY',  168, 2100, 2499, False, '15kg', False)

        # BLR <-> MAA
        fl('AI311',  ai,  BLR, MAA,  1,  6, 1, 10, 'ECONOMY',  180, 2600, 2999, True,  '15kg', True)
        fl('6E411',  ind, BLR, MAA,  2, 10, 1, 15, 'ECONOMY',  186, 2000, 2399, False, '15kg', False)
        fl('UK411',  uk,  MAA, BLR,  1,  8, 1, 10, 'ECONOMY',  168, 2500, 2899, True,  '20kg', True)

        # DEL <-> AMD (Ahmedabad)
        AMD2 = ap('AMD', 'Sardar Vallabhbhai Patel Intl Airport', 'Ahmedabad', 'Gujarat')
        fl('AI411',  ai,  DEL, AMD2, 1,  8, 1,  5, 'ECONOMY',  180, 3500, 3999, True,  '15kg', True)
        fl('6E511',  ind, DEL, AMD2, 2, 12, 1, 10, 'ECONOMY',  186, 2800, 3199, False, '15kg', False)
        fl('SG511',  sg,  AMD2,DEL,  1, 10, 1, 15, 'ECONOMY',  168, 2700, 3099, False, '15kg', False)

        # BOM <-> MAA
        fl('AI511',  ai,  BOM, MAA,  1,  7, 1, 55, 'ECONOMY',  180, 3600, 4099, True,  '15kg', True)
        fl('6E611',  ind, BOM, MAA,  2, 11, 2,  0, 'ECONOMY',  186, 2900, 3299, False, '15kg', False)
        fl('6E612',  ind, MAA, BOM,  1,  9, 1, 55, 'ECONOMY',  186, 2900, 3299, False, '15kg', False)

        # BOM <-> CCU
        fl('AI611',  ai,  BOM, CCU,  1,  9, 2, 25, 'ECONOMY',  180, 4500, 4999, True,  '15kg', True)
        fl('6E711',  ind, BOM, CCU,  2, 13, 2, 30, 'ECONOMY',  186, 3600, 4099, False, '15kg', False)

        # DEL <-> PNQ (Pune)
        fl('AI711',  ai,  DEL, PNQ,  1,  8, 2, 10, 'ECONOMY',  180, 4800, 5399, True,  '15kg', True)
        fl('6E811',  ind, DEL, PNQ,  2, 12, 2, 15, 'ECONOMY',  186, 3900, 4299, False, '15kg', False)
        fl('SG711',  sg,  PNQ, DEL,  1, 10, 2, 10, 'ECONOMY',  168, 3800, 4199, False, '15kg', False)

        # HYD <-> MAA
        fl('AI811',  ai,  HYD, MAA,  1,  7, 1, 10, 'ECONOMY',  180, 2400, 2799, True,  '15kg', True)
        fl('6E911',  ind, HYD, MAA,  2, 11, 1, 15, 'ECONOMY',  186, 1900, 2299, False, '15kg', False)

        # HYD <-> CCU
        fl('AI912',  ai,  HYD, CCU,  1,  8, 2, 20, 'ECONOMY',  180, 4200, 4699, True,  '15kg', True)
        fl('6E912',  ind, CCU, HYD,  2, 12, 2, 20, 'ECONOMY',  186, 3500, 3999, False, '15kg', False)

        # CCU <-> MAA
        fl('AI912b', ai,  CCU, MAA,  1,  9, 2, 30, 'ECONOMY',  180, 4400, 4899, True,  '15kg', True)
        fl('6E913',  ind, MAA, CCU,  2, 13, 2, 30, 'ECONOMY',  186, 3700, 4199, False, '15kg', False)

    # ------------------------------------------------------------------ #
    #  HOTELS                                                              #
    # ------------------------------------------------------------------ #
    def _seed_hotels(self):
        wifi,  _ = HotelAmenity.objects.get_or_create(name='Free WiFi',       defaults={'icon': 'wifi'})
        pool,  _ = HotelAmenity.objects.get_or_create(name='Swimming Pool',    defaults={'icon': 'pool'})
        gym,   _ = HotelAmenity.objects.get_or_create(name='Gym',              defaults={'icon': 'gym'})
        spa,   _ = HotelAmenity.objects.get_or_create(name='Spa',              defaults={'icon': 'spa'})
        park,  _ = HotelAmenity.objects.get_or_create(name='Free Parking',     defaults={'icon': 'parking'})
        rest,  _ = HotelAmenity.objects.get_or_create(name='Restaurant',       defaults={'icon': 'restaurant'})
        bar,   _ = HotelAmenity.objects.get_or_create(name='Bar',              defaults={'icon': 'bar'})
        ac,    _ = HotelAmenity.objects.get_or_create(name='Air Conditioning',  defaults={'icon': 'ac'})

        def hotel(name, city, state, ptype, stars, addr, desc, rating, reviews, ams, rooms):
            h, _ = Hotel.objects.get_or_create(name=name, city=city, defaults={
                'property_type': ptype, 'description': desc, 'star_rating': stars,
                'state': state, 'country': 'India', 'address': addr,
                'cancellation_policy': 'Free cancellation up to 48h before check-in.',
                'avg_rating': rating, 'total_reviews': reviews,
            })
            for am in ams:
                h.amenities.add(am)
            for rname, rdesc, occ, bed, price, bkfast in rooms:
                RoomType.objects.get_or_create(hotel=h, name=rname, defaults={
                    'description': rdesc, 'max_occupancy': occ, 'bed_type': bed,
                    'price_per_night': price, 'total_rooms': 20, 'available_rooms': 20,
                    'includes_breakfast': bkfast, 'is_refundable': True,
                })

        # GOA
        hotel('Sunset Beach Resort',      'Goa',       'Goa',           'RESORT', 4, 'Calangute Beach Rd, Goa',        'Beachfront resort with sea-facing rooms.',               4.3, 128, [wifi,pool,spa,rest],
              [('Deluxe Sea View','Sea-facing room with balcony',2,'King',6500,True),('Standard Room','Garden facing',2,'Queen',4500,True)])
        hotel('The Leela Goa',            'Goa',       'Goa',           'RESORT', 5, 'Mobor Beach, Cavelossim, Goa',   'Luxury resort on a private beach.',                      4.8,  312, [wifi,pool,spa,gym,rest,bar],
              [('Ocean Suite','Panoramic ocean view',2,'King',18000,True),('Deluxe Room','Lush garden view',2,'King',9500,True)])
        hotel('Cidade de Goa',            'Goa',       'Goa',           'RESORT', 5, 'Vainguinim Beach, Goa',          'Award-winning heritage resort.',                         4.6,  245, [wifi,pool,spa,rest,bar],
              [('Superior Room','Pool facing',2,'Double',7500,True),('Suite','Private terrace with sea view',2,'King',14000,True)])
        hotel('Goa Marriott Resort',      'Goa',       'Goa',           'HOTEL',  5, 'Miramar Beach, Panaji, Goa',     'Urban resort at Miramar Beach.',                         4.5,  198, [wifi,pool,gym,rest,bar],
              [('Deluxe Room','City/sea view',2,'King',8500,True)])

        # MUMBAI
        hotel('Taj Mahal Palace',         'Mumbai',    'Maharashtra',   'HOTEL',  5, 'Apollo Bunder, Colaba, Mumbai',  'Iconic heritage hotel overlooking the Gateway of India.',4.9,  876, [wifi,pool,spa,gym,rest,bar],
              [('Taj Club Room','Heritage wing, Gateway view',2,'King',22000,True),('Superior Room','City view',2,'King',14000,True)])
        hotel('The Oberoi Mumbai',        'Mumbai',    'Maharashtra',   'HOTEL',  5, 'Nariman Point, Mumbai',          'Contemporary luxury with stunning sea views.',           4.7,  543, [wifi,pool,spa,gym,rest],
              [('Premier Room','Sea-facing',2,'King',18000,True),('Deluxe Room','City view',2,'Queen',12000,True)])
        hotel('Trident Nariman Point',    'Mumbai',    'Maharashtra',   'HOTEL',  5, 'Nariman Point, Mumbai',          'Elegant hotel with panoramic Arabian Sea views.',        4.5,  421, [wifi,pool,gym,rest,bar],
              [('Superior Room','Sea view',2,'King',9500,True)])
        hotel('Hotel Residency',          'Mumbai',    'Maharashtra',   'HOTEL',  3, 'Colaba, Mumbai',                 'Budget-friendly hotel in the heart of Colaba.',          3.9,  234, [wifi,ac,rest],
              [('Standard Room','City view',2,'Double',3500,False),('Deluxe Room','City view',2,'King',4500,True)])

        # DELHI
        hotel('The Imperial New Delhi',   'Delhi',     'Delhi',         'HOTEL',  5, 'Janpath, New Delhi',             'Art Deco heritage hotel on Janpath.',                    4.8,  632, [wifi,pool,spa,gym,rest,bar],
              [('Imperial Room','Heritage decor',2,'King',16000,True),('Luxury Suite','Butler service',2,'King',35000,True)])
        hotel('ITC Maurya Delhi',         'Delhi',     'Delhi',         'HOTEL',  5, 'Sardar Patel Marg, New Delhi',   'Home to the world-renowned Bukhara restaurant.',         4.7,  489, [wifi,pool,spa,gym,rest,bar],
              [('ITC One Room','Club lounge access',2,'King',14000,True)])
        hotel('The Lalit New Delhi',      'Delhi',     'Delhi',         'HOTEL',  5, 'Barakhamba Avenue, New Delhi',   'Luxury hotel near Connaught Place.',                     4.4,  378, [wifi,pool,spa,gym,rest],
              [('Deluxe Room','City view',2,'King',9000,True),('Superior Room','Garden view',2,'Double',7000,True)])
        hotel('Hotel Broadway',           'Delhi',     'Delhi',         'HOTEL',  3, 'Asaf Ali Road, New Delhi',       'Heritage budget hotel near Old Delhi.',                  3.7,  156, [wifi,ac,rest,park],
              [('Standard Room','City view',2,'Double',2800,False)])

        # BANGALORE
        hotel('The Leela Palace Bangalore','Bangalore', 'Karnataka',    'HOTEL',  5, 'HAL Airport Rd, Bangalore',      'Palatial hotel near the old airport.',                   4.8,  512, [wifi,pool,spa,gym,rest,bar],
              [('Deluxe Room','Garden view',2,'King',12000,True),('Grand Suite','Butler service',2,'King',28000,True)])
        hotel('ITC Windsor Bangalore',    'Bangalore', 'Karnataka',     'HOTEL',  5, 'Golf Course Rd, Bangalore',      'Colonial grandeur in the heart of Bangalore.',           4.6,  389, [wifi,pool,spa,gym,rest,bar],
              [('Windsor Room','Garden view',2,'King',10000,True)])
        hotel('Lemon Tree Premier',       'Bangalore', 'Karnataka',     'HOTEL',  4, 'Ulsoor Rd, Bangalore',           'Contemporary hotel near MG Road.',                      4.1,  287, [wifi,pool,gym,rest,ac],
              [('Premium Room','City view',2,'King',5500,True),('Standard Room','Garden view',2,'Double',4000,False)])

        # JAIPUR
        hotel('Rambagh Palace',           'Jaipur',    'Rajasthan',     'HOTEL',  5, 'Bhawani Singh Rd, Jaipur',       'Former royal residence turned luxury palace hotel.',     4.9,  421, [wifi,pool,spa,gym,rest,bar],
              [('Palace Room','Heritage decor',2,'King',20000,True),('Grand Suite','Private courtyard',2,'King',45000,True)])
        hotel('Jai Mahal Palace',         'Jaipur',    'Rajasthan',     'HOTEL',  5, 'Jacob Rd, Jaipur',               'Heritage palace hotel with Mughal gardens.',             4.7,  312, [wifi,pool,spa,rest,bar],
              [('Luxury Room','Garden view',2,'King',12000,True)])
        hotel('Hotel Pearl Palace',       'Jaipur',    'Rajasthan',     'HOTEL',  3, 'Hathroi Fort, Ajmer Rd, Jaipur', 'Award-winning budget heritage hotel.',                  4.4,  876, [wifi,ac,rest,park],
              [('Standard Room','City view',2,'Double',2200,True),('Deluxe Room','Haveli view',2,'King',3200,True)])

        # MANALI
        hotel('Span Resort & Spa',        'Manali',    'Himachal Pradesh','RESORT',4,'NH-21, Kullu, Himachal Pradesh', 'Luxury riverside resort in Kullu valley.',               4.5,  198, [wifi,spa,rest,park],
              [('River View Room','Beas river facing',2,'King',8500,True),('Cottage','Private garden',2,'Double',6500,True)])
        hotel('The Himalayan',            'Manali',    'Himachal Pradesh','HOTEL', 5,'Old Manali Rd, Manali',          'Premium hotel with Himalayan views.',                    4.6,  245, [wifi,pool,spa,gym,rest],
              [('Deluxe Mountain View','Mountain facing',2,'King',10000,True)])
        hotel('Snow Valley Resorts',      'Manali',    'Himachal Pradesh','RESORT',3,'Hadimba Temple Rd, Manali',      'Budget resort near Hadimba temple.',                     3.9,  134, [wifi,ac,rest,park],
              [('Standard Room','Mountain view',2,'Double',3500,False)])

        # KERALA
        hotel('Kumarakom Lake Resort',    'Kumarakom', 'Kerala',        'RESORT', 5, 'Kumarakom, Kottayam, Kerala',    'Heritage resort on the banks of Vembanad Lake.',         4.8,  356, [wifi,pool,spa,rest,bar],
              [('Heritage Villa','Lake facing',2,'King',22000,True),('Kettu Vallam Houseboat','On water',4,'Double',35000,True)])
        hotel('Taj Green Cove Kovalam',   'Kovalam',   'Kerala',        'RESORT', 5, 'Kovalam Beach, Thiruvananthapuram','Clifftop resort overlooking the Arabian Sea.',         4.7,  289, [wifi,pool,spa,gym,rest,bar],
              [('Sea View Room','Direct sea view',2,'King',14000,True)])

        # VARANASI
        hotel('Taj Ganges',               'Varanasi',  'Uttar Pradesh', 'HOTEL',  5, 'Raja Bazar, Varanasi',           'Luxury hotel with views of the Holy Ganga.',             4.6,  234, [wifi,pool,spa,gym,rest],
              [('Deluxe Room','Pool view',2,'King',9500,True)])
        hotel('BrijRama Palace',          'Varanasi',  'Uttar Pradesh', 'HOTEL',  5, 'Darbhanga Ghat, Varanasi',       'Heritage palace on the ghats of Varanasi.',              4.8,  312, [wifi,spa,rest],
              [('Ganga View Room','Direct Ganga view',2,'King',16000,True),('Heritage Suite','Rooftop access',2,'King',25000,True)])

    # ------------------------------------------------------------------ #
    #  TRAINS  (expanded — 50+ routes covering all major cities)          #
    # ------------------------------------------------------------------ #
    def _seed_trains(self):
        def stn(code, name, city):
            s, _ = TrainStation.objects.get_or_create(code=code, defaults={'name': name, 'city': city, 'state': city})
            return s

        NDLS = stn('NDLS', 'New Delhi',              'Delhi')
        CSTM = stn('CSTM', 'Mumbai CST',             'Mumbai')
        BCT  = stn('BCT',  'Mumbai Central',         'Mumbai')
        SBC  = stn('SBC',  'Bangalore City',         'Bangalore')
        MAS  = stn('MAS',  'Chennai Central',        'Chennai')
        HWH  = stn('HWH',  'Howrah Junction',        'Kolkata')
        SC   = stn('SC',   'Secunderabad',           'Hyderabad')
        JP   = stn('JP',   'Jaipur Junction',        'Jaipur')
        ADI  = stn('ADI',  'Ahmedabad Junction',     'Ahmedabad')
        LKO  = stn('LKO',  'Lucknow NR',             'Lucknow')
        PNBE = stn('PNBE', 'Patna Junction',         'Patna')
        PUNE = stn('PUNE', 'Pune Junction',          'Pune')
        UDZ  = stn('UDZ',  'Udaipur City',           'Udaipur')
        AGC  = stn('AGC',  'Agra Cantt',             'Agra')
        GOA  = stn('MAO',  'Madgaon Junction',       'Goa')
        CDG  = stn('CDG',  'Chandigarh Junction',    'Chandigarh')
        NZM  = stn('NZM',  'Hazrat Nizamuddin',      'Delhi')
        SUR  = stn('SUR',  'Surat Station',          'Surat')
        VSKP = stn('VSKP', 'Visakhapatnam Jn',      'Visakhapatnam')
        BBS  = stn('BBS',  'Bhubaneswar Junction',   'Bhubaneswar')
        GHY  = stn('GHY',  'Guwahati Junction',      'Guwahati')
        JAT  = stn('JAT',  'Jammu Tawi',             'Jammu')
        TVC  = stn('TVC',  'Thiruvananthapuram Cen', 'Kochi')
        CBE  = stn('CBE',  'Coimbatore Junction',    'Coimbatore')
        MDU  = stn('MDU',  'Madurai Junction',       'Madurai')

        def train(num, name, orig, dest, ttype, dep, arr, runs, classes):
            t, _ = Train.objects.get_or_create(train_number=num, defaults={
                'name': name, 'origin': orig, 'destination': dest,
                'train_type': ttype, 'departure_time': dtime(*dep),
                'arrival_time': dtime(*arr), 'runs_on': runs,
            })
            for cls, seats, price in classes:
                TrainClass.objects.get_or_create(train=t, class_code=cls,
                    defaults={'total_seats': seats, 'available_seats': seats, 'price': price})

        # Delhi ↔ Mumbai
        train('12952','Mumbai Rajdhani',       NDLS,BCT,  'RAJDHANI',   (16, 0),(8,35), 'DAILY',  [('1A',24,4850),('2A',52,3200),('3A',64,2100)])
        train('12904','Golden Temple Mail',    NDLS,BCT,  'MAIL',       (20,30),(6,30), 'DAILY',  [('SL',72,800), ('3A',64,2000),('2A',48,2900)])
        train('12908','Maharashtra Exp',       NDLS,CSTM, 'EXPRESS',    (19, 0),(7,45), 'DAILY',  [('SL',72,850), ('3A',64,2050)])
        train('22210','Mumbai Duronto',        NDLS,BCT,  'DURONTO',    (23, 0),(16,0), 'MON_WED_FRI',[('2A',48,3400),('3A',64,2200)])
        train('12953','Aug Kranti Rajdhani',   BCT, NDLS, 'RAJDHANI',   (17,40),(10,55),'DAILY',  [('1A',24,4850),('2A',52,3200),('3A',64,2100)])
        train('12951','Mumbai Raj Return',     BCT, NDLS, 'RAJDHANI',   (17, 0),(8,35), 'DAILY',  [('1A',24,4800),('2A',52,3150),('3A',64,2050)])

        # Delhi ↔ Bangalore
        train('12627','Karnataka Express',     NDLS,SBC,  'EXPRESS',    (22,30),(7,30), 'DAILY',  [('SL',72,1050),('3A',64,2700),('2A',48,3900)])
        train('22691','Rajdhani-SBC',          NZM, SBC,  'RAJDHANI',   (20, 0),(5,55), 'DAILY',  [('1A',24,5500),('2A',48,3600),('3A',64,2400)])
        train('12628','Karnataka Exp Return',  SBC, NDLS, 'EXPRESS',    (20,15),(7,10), 'DAILY',  [('SL',72,1050),('3A',64,2700),('2A',48,3900)])

        # Delhi ↔ Chennai
        train('12621','Tamil Nadu Express',    NDLS,MAS,  'EXPRESS',    (22,30),(7,40), 'DAILY',  [('SL',72,1100),('3A',64,2850),('2A',48,4100)])
        train('12433','Chennai Rajdhani',      NZM, MAS,  'RAJDHANI',   (15,55),(14,35),'DAILY',  [('1A',24,5800),('2A',48,3800),('3A',64,2550)])
        train('12622','Tamil Nadu Return',     MAS, NDLS, 'EXPRESS',    (10, 0),(6, 5), 'DAILY',  [('SL',72,1100),('3A',64,2850),('2A',48,4100)])

        # Delhi ↔ Kolkata
        train('12301','Howrah Rajdhani',       NDLS,HWH,  'RAJDHANI',   (16,55),(10, 5),'DAILY',  [('1A',24,4600),('2A',48,3000),('3A',64,2000)])
        train('12303','Poorva Express',        NDLS,HWH,  'EXPRESS',    (22,15),(20, 0),'DAILY',  [('SL',72,900), ('3A',64,2200),('2A',48,3200)])
        train('12302','Howrah Raj Return',     HWH, NDLS, 'RAJDHANI',   (13,55),(7,55), 'DAILY',  [('1A',24,4600),('2A',48,3000),('3A',64,2000)])

        # Delhi ↔ Hyderabad
        train('12723','Andhra Pradesh Exp',    NDLS,SC,   'EXPRESS',    (6,55),(21,15), 'DAILY',  [('SL',72,900), ('3A',64,2300),('2A',48,3300)])
        train('12431','Nizamuddin-Hyd Raj',    NZM, SC,   'RAJDHANI',   (6,25),(6,40),  'DAILY',  [('1A',24,5200),('2A',48,3400),('3A',64,2300)])
        train('12724','Andhra Exp Return',     SC,  NDLS, 'EXPRESS',    (6,15),(22,30), 'DAILY',  [('SL',72,900), ('3A',64,2300),('2A',48,3300)])

        # Delhi ↔ Jaipur
        train('12015','Ajmer Shatabdi',        NDLS,JP,   'SHATABDI',   (6, 5),(10,40), 'DAILY',  [('CC',78,655), ('EC',56,1260)])
        train('12413','Ajmer Intercity',       NDLS,JP,   'EXPRESS',    (15,30),(19,45),'DAILY',  [('SL',72,350), ('3A',64,950)])
        train('12016','Ajmer Shatabdi Return', JP,  NDLS, 'SHATABDI',   (14,30),(19,30),'DAILY',  [('CC',78,655), ('EC',56,1260)])

        # Delhi ↔ Lucknow
        train('12003','Lucknow Shatabdi',      NDLS,LKO,  'SHATABDI',   (6,10),(12,30), 'DAILY',  [('CC',78,825), ('EC',56,1545)])
        train('12229','Lucknow Mail',          NDLS,LKO,  'MAIL',       (22, 0),(5,40), 'DAILY',  [('SL',72,420), ('3A',64,1080)])
        train('12230','Lucknow Mail Return',   LKO, NDLS, 'MAIL',       (21,30),(5,10), 'DAILY',  [('SL',72,420), ('3A',64,1080)])

        # Delhi ↔ Chandigarh
        train('12011','Kalka Shatabdi',        NDLS,CDG,  'SHATABDI',   (7,40),(10,30), 'DAILY',  [('CC',78,490), ('EC',56,920)])
        train('12029','Swarna Shatabdi',       NDLS,CDG,  'SHATABDI',   (16,25),(19,15),'DAILY',  [('CC',78,490), ('EC',56,920)])

        # Delhi ↔ Agra
        train('12279','Taj Express',           NDLS,AGC,  'EXPRESS',    (7,15),(10, 0), 'DAILY',  [('CC',78,395), ('SL',72,195)])
        train('12001','Bhopal Shatabdi',       NDLS,AGC,  'SHATABDI',   (6, 0),(8, 0),  'DAILY',  [('CC',78,625), ('EC',56,1180)])
        train('12280','Taj Exp Return',        AGC, NDLS, 'EXPRESS',    (18,30),(21,15),'DAILY',  [('CC',78,395), ('SL',72,195)])

        # Mumbai ↔ Pune
        train('12123','Deccan Queen',          CSTM,PUNE, 'EXPRESS',    (7,15),(10,25), 'DAILY',  [('CC',78,285), ('SL',72,195)])
        train('12127','Intercity Express',     CSTM,PUNE, 'EXPRESS',    (14, 5),(17,15),'DAILY',  [('SL',72,195), ('3A',64,510)])
        train('11007','Deccan Express',        CSTM,PUNE, 'EXPRESS',    (17,10),(20,20),'DAILY',  [('SL',72,180), ('3A',64,490)])
        train('12124','Deccan Queen Return',   PUNE,CSTM, 'EXPRESS',    (17,15),(20,25),'DAILY',  [('CC',78,285), ('SL',72,195)])

        # Mumbai ↔ Ahmedabad
        train('12009','Gujarat Shatabdi',      BCT, ADI,  'SHATABDI',   (6,25),(13, 5), 'DAILY',  [('CC',78,780), ('EC',56,1530)])
        train('12901','Gujarat Mail',          BCT, ADI,  'MAIL',       (22, 0),(6,20), 'DAILY',  [('SL',72,430), ('3A',64,1100),('2A',48,1600)])
        train('12902','Gujarat Mail Return',   ADI, BCT,  'MAIL',       (21,30),(5,55), 'DAILY',  [('SL',72,430), ('3A',64,1100),('2A',48,1600)])

        # Mumbai ↔ Goa
        train('10103','Mandovi Express',       CSTM,GOA,  'EXPRESS',    (7,10),(19,55), 'DAILY',  [('SL',72,450), ('3A',64,1200),('2A',48,1750)])
        train('10111','Konkan Kanya',          CSTM,GOA,  'EXPRESS',    (23, 0),(11,30),'DAILY',  [('SL',72,480), ('3A',64,1250)])
        train('10104','Mandovi Exp Return',    GOA, CSTM, 'EXPRESS',    (7, 5),(19,50), 'DAILY',  [('SL',72,450), ('3A',64,1200),('2A',48,1750)])

        # Mumbai ↔ Hyderabad
        train('17032','Mumbai-Hyd Express',    CSTM,SC,   'EXPRESS',    (19,45),(13,30),'DAILY',  [('SL',72,650), ('3A',64,1700),('2A',48,2450)])
        train('17031','Hyd-Mumbai Return',     SC,  CSTM, 'EXPRESS',    (16,30),(10,0), 'DAILY',  [('SL',72,650), ('3A',64,1700)])

        # Mumbai ↔ Bangalore
        train('11301','Udyan Express',         CSTM,SBC,  'EXPRESS',    (8, 5),(5,55),  'DAILY',  [('SL',72,650), ('3A',64,1700),('2A',48,2450)])
        train('11302','Udyan Exp Return',      SBC, CSTM, 'EXPRESS',    (19,30),(17,40),'DAILY',  [('SL',72,650), ('3A',64,1700),('2A',48,2450)])

        # Kolkata ↔ Chennai
        train('12841','Coromandel Express',    HWH, MAS,  'EXPRESS',    (14,50),(14,55),'DAILY',  [('SL',72,950), ('3A',64,2450),('2A',48,3550)])
        train('12842','Coromandel Return',     MAS, HWH,  'EXPRESS',    (8,45),(8,45),  'DAILY',  [('SL',72,950), ('3A',64,2450),('2A',48,3550)])

        # Kolkata ↔ Bangalore
        train('12863','Howrah-Yesvantpur Exp', HWH, SBC,  'EXPRESS',    (22,50),(6, 0), 'DAILY',  [('SL',72,1000),('3A',64,2600),('2A',48,3750)])
        train('12864','Yesvantpur-Howrah Ret', SBC, HWH,  'EXPRESS',    (21,30),(5,30), 'DAILY',  [('SL',72,1000),('3A',64,2600)])

        # Chennai ↔ Hyderabad
        train('12759','Charminar Express',     MAS, SC,   'EXPRESS',    (18,30),(8,40), 'DAILY',  [('SL',72,480), ('3A',64,1250),('2A',48,1800)])
        train('12760','Charminar Exp Return',  SC,  MAS,  'EXPRESS',    (18,30),(8,40), 'DAILY',  [('SL',72,480), ('3A',64,1250),('2A',48,1800)])

        # Chennai ↔ Bangalore
        train('12027','Chennai Shatabdi',      MAS, SBC,  'SHATABDI',   (6, 0),(10,30), 'DAILY',  [('CC',78,775), ('EC',56,1555)])
        train('12639','Brindavan Express',     MAS, SBC,  'EXPRESS',    (7,45),(13, 5), 'DAILY',  [('CC',78,380), ('SL',72,240)])
        train('12028','Chennai Shatabdi Ret',  SBC, MAS,  'SHATABDI',   (14,30),(19, 0),'DAILY',  [('CC',78,775), ('EC',56,1555)])

        # Bangalore ↔ Hyderabad
        train('12785','Kacheguda Express',     SBC, SC,   'EXPRESS',    (22,45),(9,45), 'DAILY',  [('SL',72,450), ('3A',64,1200),('2A',48,1750)])
        train('12786','Kacheguda Exp Return',  SC,  SBC,  'EXPRESS',    (20,30),(7,40), 'DAILY',  [('SL',72,450), ('3A',64,1200),('2A',48,1750)])

        # Mumbai ↔ Delhi (via CSTM also)
        train('12953b','Aug Kranti Raj-CSTM',  CSTM,NDLS, 'RAJDHANI',   (17,40),(10,55),'DAILY',  [('1A',24,4850),('2A',52,3200),('3A',64,2100)])
        train('12908b','Maharashtra Exp Ret',  CSTM,NDLS, 'EXPRESS',    (7,45),(18,50), 'DAILY',  [('SL',72,850), ('3A',64,2050)])
        train('12922','Flying Ranee Return',   SUR, BCT,  'EXPRESS',    (17,30),(21,10),'DAILY',  [('SL',72,250), ('3A',64,680)])

        # Delhi ↔ Patna
        train('12309','Patna Rajdhani',        NDLS,PNBE, 'RAJDHANI',   (18,25),(8,10), 'DAILY',  [('1A',24,4200),('2A',48,2750),('3A',64,1850)])
        train('12391','Shramjeevi Express',    NDLS,PNBE, 'EXPRESS',    (23,50),(16, 0),'DAILY',  [('SL',72,550), ('3A',64,1450)])
        train('12310','Patna Rajdhani Ret',    PNBE,NDLS, 'RAJDHANI',   (19,55),(10, 5),'DAILY',  [('1A',24,4200),('2A',48,2750),('3A',64,1850)])

        # Chennai ↔ Kochi
        train('12623','Chennai-TVC Mail',      MAS, TVC,  'MAIL',       (19,30),(8,15), 'DAILY',  [('SL',72,580), ('3A',64,1500),('2A',48,2150)])
        train('12624','TVC-Chennai Mail',      TVC, MAS,  'MAIL',       (9,45),(22,30), 'DAILY',  [('SL',72,580), ('3A',64,1500),('2A',48,2150)])

        # Kolkata ↔ Bhubaneswar
        train('12843','Puri Express',          HWH, BBS,  'EXPRESS',    (6,50),(11,40), 'DAILY',  [('SL',72,320), ('3A',64,840),('2A',48,1200)])
        train('12822','Dhauli Express',        HWH, BBS,  'SUPERFAST',  (18,35),(22,55),'DAILY',  [('SL',72,310), ('3A',64,820)])
        train('12844','Puri Exp Return',       BBS, HWH,  'EXPRESS',    (16,50),(22, 0),'DAILY',  [('SL',72,320), ('3A',64,840)])

        # Delhi ↔ Guwahati
        train('12423','Dibrugarh Rajdhani',    NDLS,GHY,  'RAJDHANI',   (21,15),(14,50),'DAILY',  [('1A',24,5200),('2A',48,3400),('3A',64,2300)])
        train('12505','North East Express',    NDLS,GHY,  'EXPRESS',    (18,20),(18,30),'DAILY',  [('SL',72,1050),('3A',64,2700)])

        # Delhi ↔ Jammu
        train('12425','Jammu Rajdhani',        NDLS,JAT,  'RAJDHANI',   (20, 0),(5,50), 'DAILY',  [('1A',24,3800),('2A',48,2450),('3A',64,1650)])
        train('18474','Jammu Express',         NDLS,JAT,  'EXPRESS',    (22,45),(10, 5),'DAILY',  [('SL',72,480), ('3A',64,1250)])
        train('12426','Jammu Raj Return',      JAT, NDLS, 'RAJDHANI',   (22,15),(7,55), 'DAILY',  [('1A',24,3800),('2A',48,2450),('3A',64,1650)])

        # Delhi ↔ Udaipur
        train('12963','Mewar Express',         NDLS,UDZ,  'EXPRESS',    (19,40),(7,30), 'DAILY',  [('SL',72,480), ('3A',64,1250),('2A',48,1800)])
        train('12964','Mewar Exp Return',      UDZ, NDLS, 'EXPRESS',    (19,10),(7, 0), 'DAILY',  [('SL',72,480), ('3A',64,1250),('2A',48,1800)])

        # Chennai → Coimbatore / Madurai
        train('12673','Cheran Express',        MAS, CBE,  'EXPRESS',    (22,15),(6,10), 'DAILY',  [('SL',72,420), ('3A',64,1100),('2A',48,1600)])
        train('12637','Pandian Express',       MAS, MDU,  'EXPRESS',    (21,40),(5,55), 'DAILY',  [('SL',72,380), ('3A',64,1000),('2A',48,1450)])
        train('12638','Pandian Exp Return',    MDU, MAS,  'EXPRESS',    (17,30),(1,40), 'DAILY',  [('SL',72,380), ('3A',64,1000),('2A',48,1450)])

        # ── EXTRA trains to ensure 4-5 per route ──────────────────────

        # Delhi ↔ Mumbai (more)
        train('12139','Sewagram Express',      NDLS,CSTM, 'EXPRESS',    (7,15),(8,30),  'DAILY',  [('SL',72,820), ('3A',64,2000),('2A',48,2900)])
        train('12137','Punjab Mail',           NDLS,CSTM, 'MAIL',       (18,10),(8,0),  'DAILY',  [('SL',72,790), ('3A',64,1950)])
        train('22221','CSMT Rajdhani',         NDLS,CSTM, 'RAJDHANI',   (16,35),(10,5), 'DAILY',  [('1A',24,4900),('2A',48,3250),('3A',64,2150)])
        train('22222','CSMT Raj Return',       CSTM,NDLS, 'RAJDHANI',   (16,10),(9,55), 'DAILY',  [('1A',24,4900),('2A',48,3250),('3A',64,2150)])
        train('12140','Sewagram Exp Return',   CSTM,NDLS, 'EXPRESS',    (5,40),(6,45),  'DAILY',  [('SL',72,820), ('3A',64,2000)])

        # Delhi ↔ Bangalore (more)
        train('16590','Rani Chennamma Exp',    NDLS,SBC,  'EXPRESS',    (11, 0),(18,45),'DAILY',  [('SL',72,1080),('3A',64,2750),('2A',48,3950)])
        train('12649','Karnataka Sampark',     NDLS,SBC,  'SUPERFAST',  (23,45),(9,30), 'DAILY',  [('SL',72,1020),('3A',64,2650)])
        train('12650','Karnataka Samp Ret',    SBC, NDLS, 'SUPERFAST',  (22,30),(8,20), 'DAILY',  [('SL',72,1020),('3A',64,2650)])
        train('16209','Mysore Exp',            NZM, SBC,  'EXPRESS',    (21,50),(7,40), 'DAILY',  [('SL',72,1000),('3A',64,2600)])

        # Delhi ↔ Chennai (more)
        train('12615','Grand Trunk Exp',       NDLS,MAS,  'EXPRESS',    (6,30),(17,10), 'DAILY',  [('SL',72,1080),('3A',64,2800),('2A',48,4050)])
        train('22617','King Fisher Exp',       NZM, MAS,  'SUPERFAST',  (14,30),(19,45),'DAILY',  [('SL',72,1050),('3A',64,2750)])
        train('12616','Grand Trunk Return',    MAS, NDLS, 'EXPRESS',    (7, 0),(17,40), 'DAILY',  [('SL',72,1080),('3A',64,2800)])

        # Delhi ↔ Kolkata (more)
        train('12381','Poorva Exp AC',         NDLS,HWH,  'EXPRESS',    (8,10),(6, 5),  'DAILY',  [('3A',64,2300),('2A',48,3300)])
        train('12311','Kalka Mail',            NDLS,HWH,  'MAIL',       (19,40),(19,40),'DAILY',  [('SL',72,920), ('3A',64,2250)])
        train('12312','Kalka Mail Return',     HWH, NDLS, 'MAIL',       (19,30),(19,10),'DAILY',  [('SL',72,920), ('3A',64,2250)])

        # Delhi ↔ Hyderabad (more)
        train('12649b','Sampark Kranti Exp',   NZM, SC,   'SUPERFAST',  (11,55),(9,25), 'DAILY',  [('SL',72,920), ('3A',64,2350),('2A',48,3400)])
        train('12650b','Sampark Krant Ret',    SC,  NZM,  'SUPERFAST',  (13, 0),(10,30),'DAILY',  [('SL',72,920), ('3A',64,2350)])

        # Delhi ↔ Jaipur (more)
        train('12195','Ajmer Express',         NDLS,JP,   'EXPRESS',    (10,30),(15,10),'DAILY',  [('CC',78,450), ('SL',72,300),('3A',64,800)])
        train('19609','Udaipur Express',       NDLS,JP,   'EXPRESS',    (18,50),(23,30),'DAILY',  [('SL',72,320), ('3A',64,850)])
        train('12196','Ajmer Exp Return',      JP,  NDLS, 'EXPRESS',    (14,45),(19,25),'DAILY',  [('CC',78,450), ('SL',72,300)])
        train('12957','Swarna Jayanti Raj',    NDLS,JP,   'RAJDHANI',   (17,50),(22,30),'DAILY',  [('1A',24,3200),('2A',48,2100),('3A',64,1400)])

        # Mumbai ↔ Pune (more)
        train('11009','Sinhagad Express',      CSTM,PUNE, 'EXPRESS',    (5,30),(8,55),  'DAILY',  [('SL',72,185), ('3A',64,480)])
        train('17411','Mahalaxmi Exp',         CSTM,PUNE, 'EXPRESS',    (6,35),(10, 0), 'DAILY',  [('SL',72,175), ('3A',64,460)])
        train('11010','Sinhagad Exp Return',   PUNE,CSTM, 'EXPRESS',    (19,15),(22,35),'DAILY',  [('SL',72,185), ('3A',64,480)])
        train('12129','Azad Hind Express',     CSTM,PUNE, 'EXPRESS',    (20,30),(23,50),'DAILY',  [('SL',72,200), ('3A',64,520)])

        # Mumbai ↔ Goa (more)
        train('10201','Konkan Express',        LKO, GOA,  'EXPRESS',    (10,30),(6,45), 'DAILY',  [('SL',72,500), ('3A',64,1300),('2A',48,1900)])
        train('12133','Mangala Exp',           CSTM,GOA,  'EXPRESS',    (21, 0),(9,30), 'DAILY',  [('SL',72,470), ('3A',64,1220)])
        train('12134','Mangala Exp Return',    GOA, CSTM, 'EXPRESS',    (20,45),(9,15), 'DAILY',  [('SL',72,470), ('3A',64,1220)])
        train('16345','Thiruvananthapuram Exp',CSTM,GOA,  'EXPRESS',    (11,15),(22,40),'DAILY',  [('SL',72,440), ('3A',64,1150)])

        # Mumbai ↔ Bangalore (more)
        train('17317','Hubli Express',         CSTM,SBC,  'EXPRESS',    (14,55),(12,45),'DAILY',  [('SL',72,680), ('3A',64,1750)])
        train('11006','Chalukya Express',      CSTM,SBC,  'EXPRESS',    (18,20),(17,10),'DAILY',  [('SL',72,660), ('3A',64,1720)])
        train('17318','Hubli Exp Return',      SBC, CSTM, 'EXPRESS',    (13,35),(11,30),'DAILY',  [('SL',72,680), ('3A',64,1750)])
        train('11005','Chalukya Exp Return',   SBC, CSTM, 'EXPRESS',    (14,10),(12,50),'DAILY',  [('SL',72,660), ('3A',64,1720)])

        # Mumbai ↔ Hyderabad (more)
        train('17001','Hyderabad Express',     CSTM,SC,   'EXPRESS',    (14,20),(10,30),'DAILY',  [('SL',72,640), ('3A',64,1680)])
        train('17002','Hyd Exp Return',        SC,  CSTM, 'EXPRESS',    (22,15),(19,0), 'DAILY',  [('SL',72,640), ('3A',64,1680)])
        train('11071','Kamayani Express',      CSTM,SC,   'EXPRESS',    (23,50),(20,15),'DAILY',  [('SL',72,610), ('3A',64,1600)])

        # Mumbai ↔ Ahmedabad (more)
        train('19015','Saurashtra Exp',        BCT, ADI,  'EXPRESS',    (5,55),(12,30), 'DAILY',  [('SL',72,410), ('3A',64,1050)])
        train('12937','Garba Express',         BCT, ADI,  'EXPRESS',    (23,45),(7,0),  'DAILY',  [('SL',72,420), ('3A',64,1080)])
        train('19016','Saurashtra Return',     ADI, BCT,  'EXPRESS',    (12,40),(19,10),'DAILY',  [('SL',72,410), ('3A',64,1050)])
        train('12938','Garba Exp Return',      ADI, BCT,  'EXPRESS',    (22,30),(5,45), 'DAILY',  [('SL',72,420), ('3A',64,1080)])

        # Chennai ↔ Bangalore (more)
        train('12007','Shatabdi Express B',    MAS, SBC,  'SHATABDI',   (15, 0),(19,30),'DAILY',  [('CC',78,760), ('EC',56,1520)])
        train('12677','Ernakulam Exp',         MAS, SBC,  'EXPRESS',    (17,35),(22,55),'DAILY',  [('SL',72,360), ('3A',64,950)])
        train('12678','Ernakulam Return',      SBC, MAS,  'EXPRESS',    (7,15),(12,30), 'DAILY',  [('SL',72,360), ('3A',64,950)])
        train('22625','Dr. MGR Anniversary',   MAS, SBC,  'SUPERFAST',  (6,55),(11,30), 'DAILY',  [('CC',78,600), ('SL',72,380)])

        # Chennai ↔ Hyderabad (more)
        train('12663','Howrah SF',             MAS, SC,   'SUPERFAST',  (7, 0),(17,45), 'DAILY',  [('SL',72,490), ('3A',64,1280),('2A',48,1850)])
        train('17057','Devagiri Express',      MAS, SC,   'EXPRESS',    (9,30),(21,0),  'DAILY',  [('SL',72,460), ('3A',64,1200)])
        train('12664','Howrah SF Return',      SC,  MAS,  'SUPERFAST',  (14,20),(1,10), 'DAILY',  [('SL',72,490), ('3A',64,1280)])

        # Kolkata ↔ Bangalore (more)
        train('12507','Trivandrum Exp',        HWH, SBC,  'EXPRESS',    (9,40),(21,35), 'DAILY',  [('SL',72,1020),('3A',64,2650)])
        train('12658','Chennai Mail',          HWH, MAS,  'MAIL',       (13,50),(14,30),'DAILY',  [('SL',72,960), ('3A',64,2480)])
        train('12657','Chennai Mail Ret',      MAS, HWH,  'MAIL',       (9, 0),(9,30),  'DAILY',  [('SL',72,960), ('3A',64,2480)])

        # Bangalore ↔ Hyderabad (more)
        train('17603','Prashanti Nilayam',     SBC, SC,   'EXPRESS',    (6,45),(14,10), 'DAILY',  [('SL',72,440), ('3A',64,1150)])
        train('77611','Bangalore-Hyd DEMU',    SBC, SC,   'EXPRESS',    (9,20),(17,5),  'DAILY',  [('2S',80,250)])
        train('17604','Prashanti Return',      SC,  SBC,  'EXPRESS',    (14,30),(22, 0),'DAILY',  [('SL',72,440), ('3A',64,1150)])
        train('17605','Nanda Devi Exp',        SBC, SC,   'EXPRESS',    (19,30),(3,30), 'DAILY',  [('SL',72,460), ('3A',64,1200)])

        # Hyderabad ↔ Chennai (more)
        train('12603','Chennai Exp',           SC,  MAS,  'EXPRESS',    (21,20),(7,30), 'DAILY',  [('SL',72,470), ('3A',64,1230),('2A',48,1780)])
        train('17643','Circar Express',        SC,  VSKP, 'EXPRESS',    (7,15),(16,50), 'DAILY',  [('SL',72,360), ('3A',64,950)])
        train('17644','Circar Exp Return',     VSKP,SC,   'EXPRESS',    (18,30),(3,55), 'DAILY',  [('SL',72,360), ('3A',64,950)])

        # Kolkata ↔ Bhubaneswar (more)
        train('12704','Falaknuma Exp',         HWH, BBS,  'SUPERFAST',  (7,15),(12,40), 'DAILY',  [('SL',72,330), ('3A',64,860)])
        train('12073','Jan Shatabdi BBS',      HWH, BBS,  'SHATABDI',   (6, 0),(10,55), 'DAILY',  [('CC',78,480), ('2S',80,190)])
        train('12074','Jan Shatabdi Ret',      BBS, HWH,  'SHATABDI',   (17,30),(22,25),'DAILY',  [('CC',78,480), ('2S',80,190)])

        # Pune ↔ other cities
        train('12127b','Pune-Hyd Express',     PUNE,SC,   'EXPRESS',    (22, 0),(12,20),'DAILY',  [('SL',72,620), ('3A',64,1600),('2A',48,2300)])
        train('11028','Chennai Mail Pune',     PUNE,MAS,  'MAIL',       (20,15),(21,45),'DAILY',  [('SL',72,950), ('3A',64,2450)])
        train('11027','Chennai Mail Ret Pune', MAS, PUNE, 'MAIL',       (10, 0),(11,40),'DAILY',  [('SL',72,950), ('3A',64,2450)])

        # Delhi ↔ Lucknow (more)
        train('12235','Lucknow Rajdhani',      NDLS,LKO,  'RAJDHANI',   (8, 5),(13,25), 'DAILY',  [('1A',24,3500),('2A',48,2300),('3A',64,1550)])
        train('14236','Begampura Express',     NDLS,LKO,  'EXPRESS',    (23,30),(9,20), 'DAILY',  [('SL',72,400), ('3A',64,1020)])
        train('14235','Begampura Exp Ret',     LKO, NDLS, 'EXPRESS',    (22,10),(8,10), 'DAILY',  [('SL',72,400), ('3A',64,1020)])

        # Delhi ↔ Chandigarh (more)
        train('12013','Amritsar Shatabdi',     NDLS,CDG,  'SHATABDI',   (7,20),(10, 5), 'DAILY',  [('CC',78,510), ('EC',56,960)])
        train('12919','Malwa Express',         NDLS,CDG,  'EXPRESS',    (16, 0),(19, 0),'DAILY',  [('SL',72,310), ('3A',64,820)])
        train('12920','Malwa Exp Return',      CDG, NDLS, 'EXPRESS',    (6,15),(9,15),  'DAILY',  [('SL',72,310), ('3A',64,820)])

        # Delhi ↔ Agra (more)
        train('12237','Begampura Exp Agra',    NDLS,AGC,  'EXPRESS',    (15, 0),(17,45),'DAILY',  [('CC',78,280), ('SL',72,155)])
        train('12627c','Agra SF',              NDLS,AGC,  'SUPERFAST',  (12,45),(15,15),'DAILY',  [('CC',78,300), ('SL',72,170)])
        train('12238','Begampura Agra Ret',    AGC, NDLS, 'EXPRESS',    (10,20),(13,10),'DAILY',  [('CC',78,280), ('SL',72,155)])

        # Kolkata ↔ Delhi (more)
        train('12305','Rajdhani Exp Kolkata',  HWH, NDLS, 'RAJDHANI',   (20, 5),(13,55),'DAILY',  [('1A',24,4600),('2A',48,3000),('3A',64,2000)])
        train('12321','Howrah Mail',           HWH, NDLS, 'MAIL',       (23,50),(5,20), 'DAILY',  [('SL',72,930), ('3A',64,2250)])
        train('12322','Howrah Mail Return',    NDLS,HWH,  'MAIL',       (15,40),(22, 0),'DAILY',  [('SL',72,930), ('3A',64,2250)])

    # ------------------------------------------------------------------ #
    #  BUSES                                                               #
    # ------------------------------------------------------------------ #
    def _seed_buses(self, now):
        def opr(name, rating, reviews):
            o, _ = BusOperator.objects.get_or_create(name=name, defaults={'rating': rating, 'total_reviews': reviews})
            return o

        intracity  = opr('IntrCity SmartBus',    4.2, 540)
        redbus_opr = opr('RedBus Premier',       4.0, 1230)
        vrl        = opr('VRL Travels',          4.3, 987)
        parveen    = opr('Parveen Travels',      4.1, 756)
        neeta      = opr('Neeta Travels',        4.4, 623)
        orange     = opr('Orange Travels',       4.2, 534)
        royal      = opr('Royal Cruiser',        3.9, 412)
        jabbar     = opr('Jabbar Travels',       4.0, 389)
        paulo      = opr('Paulo Travels',        4.5, 298)
        ktc        = opr('KTC (Goa Govt)',       3.8, 567)

        def bus(opr, num, orig, dest, btype, dep_days, dep_h, arr_days, arr_h, seats, price,
                amenities, boarding, dropping, cancel_policy):
            b, created = Bus.objects.get_or_create(
                operator=opr, bus_number=num, origin_city=orig, destination_city=dest,
                defaults={
                    'bus_type': btype,
                    'departure_time': now + timedelta(days=dep_days, hours=dep_h),
                    'arrival_time':   now + timedelta(days=arr_days, hours=arr_h),
                    'total_seats': seats, 'available_seats': seats, 'price': price,
                    'amenities': amenities,
                    'boarding_points': boarding,
                    'dropping_points': dropping,
                    'cancellation_policy': cancel_policy,
                },
            )
            if created:
                for i in range(1, seats + 1):
                    BusSeat.objects.create(bus=b, seat_number=str(i),
                        seat_type='SLEEPER_LOWER' if i % 2 else 'SLEEPER_UPPER')

        # Delhi – Jaipur
        bus(intracity, 'RJ14-PA-1234', 'Delhi',     'Jaipur',    'AC_SLEEPER',  1, 22, 2,  4, 36, 899,  'WiFi,Charging,Blanket,Water',   'Kashmere Gate,Dhaula Kuan',   'Sindhi Camp,Vaishali Nagar',     'Free cancel 6h before')
        bus(redbus_opr,'DL-RJ-5678',   'Delhi',     'Jaipur',    'AC_SEATER',   2, 21, 3,  2, 45, 649,  'WiFi,Charging,AC',              'ISBT Kashmere Gate',           'Narayan Singh Circle',           'Free cancel 2h before')
        bus(royal,     'RJ01-PA-999',  'Delhi',     'Jaipur',    'NON_AC_SLEEPER',3,23, 4,  5, 40, 449,  'Charging',                      'Anand Vihar',                  'Sindhi Camp',                    'No refund')

        # Delhi – Agra
        bus(neeta,     'UP80-AB-1111', 'Delhi',     'Agra',      'AC_SEATER',   1, 7,  1, 11, 48, 350,  'WiFi,AC,Charging',              'ISBT Sarai Kale Khan',         'Agra Fort Bus Stand',            'Free cancel 3h before')
        bus(parveen,   'UP80-CD-2222', 'Delhi',     'Agra',      'AC_SLEEPER',  2, 23, 3,  3, 36, 499,  'WiFi,Charging,Blanket',         'Dhaula Kuan',                  'Taj Nagri Bus Stand',            'Free cancel 6h before')

        # Delhi – Chandigarh
        bus(intracity, 'PB10-EF-3333', 'Delhi',     'Chandigarh','AC_SEATER',   1, 8,  1, 12, 45, 599,  'WiFi,Charging,AC,Water',        'ISBT Kashmere Gate,Azadpur',   'ISBT Sector 43,Sector 22',       'Free cancel 2h before')
        bus(vrl,       'HR26-GH-4444', 'Delhi',     'Chandigarh','VOLVO',       3, 22, 4,  2, 40, 749,  'WiFi,AC,Charging,Blanket,Pillow','Dhaula Kuan',                 'ISBT Sector 43',                 'Free cancel 6h before')

        # Mumbai – Pune
        bus(neeta,     'MH12-IJ-5555', 'Mumbai',    'Pune',      'AC_SEATER',   1, 7,  1, 11, 48, 299,  'WiFi,AC,Charging',              'Dadar,Thane',                  'Shivajinagar,Pune Station',      'Free cancel 2h before')
        bus(paulo,     'MH04-KL-6666', 'Mumbai',    'Pune',      'VOLVO',       2, 22, 3,  2, 40, 449,  'WiFi,AC,Charging,Blanket',      'Borivali,Dadar,Thane',         'Shivajinagar,Katraj',            'Free cancel 4h before')
        bus(vrl,       'MH14-MN-7777', 'Mumbai',    'Pune',      'AC_SLEEPER',  1, 23, 2,  3, 36, 399,  'WiFi,Charging,Blanket,Pillow',  'Dadar',                        'Shivajinagar',                   'Free cancel 6h before')

        # Mumbai – Goa
        bus(paulo,     'GA01-OP-8888', 'Mumbai',    'Goa',       'AC_SLEEPER',  1, 18, 2,  7, 36, 999,  'WiFi,Charging,Blanket,Pillow',  'Borivali,Dadar,Panvel',        'Panaji,Mapusa,Calangute',        'Free cancel 6h before')
        bus(ktc,       'GA01-QR-9999', 'Mumbai',    'Goa',       'VOLVO',       2, 19, 3,  8, 45, 1199, 'WiFi,AC,Charging,Blanket,Pillow,Water','Borivali,Thane',         'Panaji,Margao',                  'Free cancel 12h before')
        bus(orange,    'GA02-ST-1010', 'Mumbai',    'Goa',       'NON_AC_SLEEPER',3,20, 4,  9, 40, 699,  'Charging',                      'Dadar,Panvel',                 'Panaji,Calangute',               'No refund')

        # Bangalore – Hyderabad
        bus(vrl,       'KA01-UV-1111', 'Bangalore', 'Hyderabad', 'VOLVO',       1, 20, 2,  8, 45, 899,  'WiFi,AC,Charging,Blanket,Water','Majestic,Hebbal',              'Miyapur,MGBS',                   'Free cancel 6h before')
        bus(orange,    'AP28-WX-2222', 'Bangalore', 'Hyderabad', 'AC_SLEEPER',  2, 21, 3,  9, 36, 749,  'WiFi,Charging,Blanket',         'Majestic',                     'MGBS,Secunderabad',              'Free cancel 4h before')

        # Bangalore – Chennai
        bus(parveen,   'TN07-YZ-3333', 'Bangalore', 'Chennai',   'AC_SLEEPER',  1, 21, 2,  5, 36, 649,  'WiFi,Charging,Blanket,Pillow',  'Majestic,Electronic City',     'Koyambedu,Chennai Central',      'Free cancel 6h before')
        bus(jabbar,    'TN01-AB-4444', 'Bangalore', 'Chennai',   'VOLVO',       2, 22, 3,  6, 45, 799,  'WiFi,AC,Charging,Blanket,Water','Majestic',                     'Koyambedu',                      'Free cancel 4h before')

        # Hyderabad – Chennai
        bus(jabbar,    'AP09-CD-5555', 'Hyderabad', 'Chennai',   'AC_SLEEPER',  1, 19, 2,  7, 36, 799,  'WiFi,Charging,Blanket',         'MGBS,LB Nagar',                'Koyambedu,Chennai Central',      'Free cancel 6h before')
        bus(vrl,       'TN22-EF-6666', 'Hyderabad', 'Chennai',   'VOLVO',       2, 20, 3,  8, 45, 949,  'WiFi,AC,Charging,Blanket,Water','MGBS',                         'Koyambedu',                      'Free cancel 4h before')

        # Kolkata – Bhubaneswar
        bus(redbus_opr,'OD02-GH-7777', 'Kolkata',   'Bhubaneswar','AC_SLEEPER', 1, 20, 2,  7, 36, 699,  'WiFi,Charging,Blanket,Pillow',  'Esplanade,Ultadanga',          'Master Canteen,Bhubaneswar Rly', 'Free cancel 6h before')

        # Delhi – Mumbai (overnight)
        bus(vrl,       'MH01-DL-1100', 'Delhi',     'Mumbai',    'AC_SLEEPER',  1, 18, 2, 16, 36, 1599, 'WiFi,Charging,Blanket,Pillow',  'ISBT Kashmere Gate,Dhaula Kuan','Dadar,Borivali',                 'Free cancel 12h before')
        bus(neeta,     'MH02-DL-1200', 'Delhi',     'Mumbai',    'VOLVO',       2, 19, 3, 17, 45, 1799, 'WiFi,AC,Charging,Blanket,Water','Anand Vihar',                  'Dadar,Thane',                    'Free cancel 6h before')

        # Delhi – Pune
        bus(redbus_opr,'MH15-DL-1300', 'Delhi',     'Pune',      'AC_SLEEPER',  1, 17, 2, 16, 36, 1699, 'WiFi,Charging,Blanket,Pillow',  'ISBT Kashmere Gate',           'Shivajinagar,Swargate',          'Free cancel 12h before')
        bus(parveen,   'MH16-DL-1400', 'Delhi',     'Pune',      'VOLVO',       3, 18, 4, 17, 45, 1899, 'WiFi,AC,Charging,Blanket,Water','Dhaula Kuan,Azadpur',          'Shivajinagar,Pune Station',      'Free cancel 6h before')

        # Delhi – Hyderabad
        bus(vrl,       'TS09-DL-1500', 'Delhi',     'Hyderabad', 'AC_SLEEPER',  1, 16, 2, 18, 36, 1299, 'WiFi,Charging,Blanket,Pillow',  'ISBT Kashmere Gate',           'MGBS,Secunderabad',              'Free cancel 12h before')

        # Delhi – Bangalore
        bus(orange,    'KA19-DL-1600', 'Delhi',     'Bangalore', 'VOLVO',       1, 15, 3, 10, 45, 1999, 'WiFi,AC,Charging,Blanket,Water','Dhaula Kuan',                  'Majestic,Electronic City',       'Free cancel 12h before')

        # Mumbai – Hyderabad
        bus(jabbar,    'TS10-MH-1700', 'Mumbai',    'Hyderabad', 'AC_SLEEPER',  1, 19, 2,  7, 36, 799,  'WiFi,Charging,Blanket,Pillow',  'Dadar,Thane',                  'MGBS,Secunderabad',              'Free cancel 6h before')
        bus(vrl,       'TS11-MH-1800', 'Mumbai',    'Hyderabad', 'VOLVO',       2, 20, 3,  8, 45, 949,  'WiFi,AC,Charging,Blanket,Water','Borivali,Dadar',               'MGBS',                           'Free cancel 4h before')

        # Mumbai – Bangalore
        bus(neeta,     'KA20-MH-1900', 'Mumbai',    'Bangalore', 'AC_SLEEPER',  1, 21, 2,  9, 36, 899,  'WiFi,Charging,Blanket,Pillow',  'Dadar,Borivali',               'Majestic,Hebbal',                'Free cancel 6h before')
        bus(parveen,   'KA21-MH-2000', 'Mumbai',    'Bangalore', 'VOLVO',       2, 22, 3, 10, 45, 1099, 'WiFi,AC,Charging,Blanket,Water','Thane,Dadar',                  'Majestic',                       'Free cancel 4h before')

        # Pune – Goa
        bus(paulo,     'GA03-PN-2100', 'Pune',      'Goa',       'AC_SLEEPER',  1, 20, 2,  5, 36, 799,  'WiFi,Charging,Blanket,Pillow',  'Swargate,Shivajinagar',        'Panaji,Mapusa',                  'Free cancel 6h before')
        bus(ktc,       'GA04-PN-2200', 'Pune',      'Goa',       'VOLVO',       2, 21, 3,  6, 45, 949,  'WiFi,AC,Charging,Blanket,Water','Pune Station',                 'Panaji,Margao',                  'Free cancel 4h before')

        # Chennai – Bangalore (reverse)
        bus(vrl,       'KA22-CN-2300', 'Chennai',   'Bangalore', 'AC_SLEEPER',  1, 21, 2,  5, 36, 649,  'WiFi,Charging,Blanket',         'Koyambedu',                    'Majestic,Electronic City',       'Free cancel 4h before')

        # Hyderabad – Bangalore (reverse)
        bus(orange,    'KA23-HY-2400', 'Hyderabad', 'Bangalore', 'VOLVO',       1, 20, 2,  8, 45, 849,  'WiFi,AC,Charging,Blanket,Water','MGBS',                         'Majestic,Hebbal',                'Free cancel 4h before')

        # ── EXTRA BUSES — 4-5 per route ─────────────────────────────────

        # Delhi – Jaipur (more)
        bus(vrl,       'RJ15-DL-J1',  'Delhi',     'Jaipur',    'VOLVO',       1,  6, 1, 11, 40, 799,  'WiFi,AC,Charging,Blanket',      'ISBT Kashmere Gate',           'Sindhi Camp',                    'Free cancel 4h before')
        bus(neeta,     'RJ15-DL-J2',  'Delhi',     'Jaipur',    'AC_SEATER',   2,  7, 2, 12, 48, 549,  'WiFi,Charging,AC',              'Dhaula Kuan',                  'Narayan Singh Circle',           'Free cancel 2h before')
        bus(parveen,   'RJ15-DL-J3',  'Delhi',     'Jaipur',    'LUXURY',      1, 20, 2,  2, 32, 1099, 'WiFi,AC,Charging,Snacks,Water', 'Connaught Place',              'Civil Lines,Jaipur',             'Free cancel 8h before')
        bus(jabbar,    'RJ15-DL-J4',  'Jaipur',    'Delhi',     'AC_SLEEPER',  1, 21, 2,  3, 36, 849,  'WiFi,Charging,Blanket',         'Sindhi Camp',                  'ISBT Kashmere Gate',             'Free cancel 6h before')
        bus(redbus_opr,'RJ15-DL-J5',  'Jaipur',    'Delhi',     'VOLVO',       2,  8, 2, 13, 40, 699,  'WiFi,AC,Charging',              'Narayan Singh Circle',         'Dhaula Kuan',                    'Free cancel 4h before')

        # Delhi – Agra (more)
        bus(vrl,       'UP81-DL-A1',  'Delhi',     'Agra',      'VOLVO',       1,  6, 1, 10, 40, 449,  'WiFi,AC,Charging',              'ISBT Kashmere Gate',           'Agra Fort Bus Stand',            'Free cancel 4h before')
        bus(royal,     'UP81-DL-A2',  'Delhi',     'Agra',      'AC_SEATER',   2, 14, 2, 18, 48, 299,  'WiFi,Charging,AC',              'Anand Vihar',                  'Taj Nagri',                      'Free cancel 2h before')
        bus(orange,    'UP81-DL-A3',  'Agra',      'Delhi',     'AC_SLEEPER',  1, 22, 2,  2, 36, 499,  'WiFi,Charging,Blanket',         'Taj Nagri Bus Stand',          'ISBT Kashmere Gate',             'Free cancel 6h before')

        # Delhi – Chandigarh (more)
        bus(neeta,     'PB11-DL-C1',  'Delhi',     'Chandigarh','AC_SEATER',   1, 10, 1, 14, 48, 499,  'WiFi,Charging,AC',              'ISBT Kashmere Gate',           'ISBT Sector 43',                 'Free cancel 2h before')
        bus(parveen,   'PB11-DL-C2',  'Delhi',     'Chandigarh','LUXURY',      2,  7, 2, 11, 32, 899,  'WiFi,AC,Charging,Snacks',       'Connaught Place',              'Sector 17,Chandigarh',           'Free cancel 6h before')
        bus(redbus_opr,'PB11-DL-C3',  'Chandigarh','Delhi',     'VOLVO',       1, 15, 1, 19, 40, 699,  'WiFi,AC,Charging,Blanket',      'ISBT Sector 43',               'Dhaula Kuan',                    'Free cancel 4h before')
        bus(jabbar,    'PB11-DL-C4',  'Chandigarh','Delhi',     'AC_SEATER',   2,  9, 2, 13, 48, 499,  'WiFi,Charging,AC',              'Sector 22',                    'ISBT Kashmere Gate',             'Free cancel 2h before')

        # Mumbai – Pune (more)
        bus(paulo,     'MH12-MB-P1',  'Mumbai',    'Pune',      'VOLVO',       2, 22, 3,  2, 40, 449,  'WiFi,AC,Charging,Blanket',      'Borivali,Dadar,Thane',         'Shivajinagar,Katraj',            'Free cancel 4h before')
        bus(vrl,       'MH12-MB-P2',  'Mumbai',    'Pune',      'AC_SLEEPER',  1, 23, 2,  3, 36, 399,  'WiFi,Charging,Blanket,Pillow',  'Dadar',                        'Shivajinagar',                   'Free cancel 6h before')
        bus(redbus_opr,'MH12-MB-P3',  'Mumbai',    'Pune',      'LUXURY',      1, 20, 1, 23, 32, 699,  'WiFi,AC,Charging,Snacks,Water', 'Bandra,Dadar',                 'Pune Station,Swargate',          'Free cancel 8h before')
        bus(orange,    'MH12-MB-P4',  'Pune',      'Mumbai',    'AC_SEATER',   1,  7, 1, 11, 48, 299,  'WiFi,AC,Charging',              'Shivajinagar,Pune Station',    'Dadar,Borivali',                 'Free cancel 2h before')
        bus(ktc,       'MH12-MB-P5',  'Pune',      'Mumbai',    'VOLVO',       2,  8, 2, 12, 40, 449,  'WiFi,AC,Charging,Blanket',      'Swargate,Katraj',              'Dadar,Thane',                    'Free cancel 4h before')

        # Mumbai – Goa (more)
        bus(redbus_opr,'GA01-MB-G1',  'Mumbai',    'Goa',       'VOLVO',       2, 19, 3,  8, 45, 1199, 'WiFi,AC,Charging,Blanket,Water','Borivali,Thane',               'Panaji,Margao',                  'Free cancel 12h before')
        bus(orange,    'GA02-MB-G2',  'Mumbai',    'Goa',       'NON_AC_SLEEPER',3,20,4,  9, 40, 699,  'Charging',                      'Dadar,Panvel',                 'Panaji,Calangute',               'No refund')
        bus(vrl,       'GA02-MB-G3',  'Mumbai',    'Goa',       'LUXURY',      1, 17, 2,  6, 32, 1599, 'WiFi,AC,Charging,Snacks,Movie', 'Bandra,Dadar,Panvel',          'Panaji,Mapusa',                  'Free cancel 12h before')
        bus(neeta,     'GA02-MB-G4',  'Goa',       'Mumbai',    'AC_SLEEPER',  1, 20, 2,  9, 36, 1099, 'WiFi,Charging,Blanket',         'Panaji,Margao',                'Dadar,Borivali',                 'Free cancel 6h before')
        bus(ktc,       'GA02-MB-G5',  'Goa',       'Mumbai',    'VOLVO',       2, 21, 3, 10, 45, 1249, 'WiFi,AC,Charging,Blanket,Water','Panaji,Calangute',             'Borivali,Dadar',                 'Free cancel 8h before')

        # Bangalore – Chennai (more)
        bus(vrl,       'TN08-BL-C1',  'Bangalore', 'Chennai',   'VOLVO',       1, 22, 2,  6, 45, 799,  'WiFi,AC,Charging,Blanket,Water','Majestic',                     'Koyambedu',                      'Free cancel 4h before')
        bus(redbus_opr,'TN08-BL-C2',  'Bangalore', 'Chennai',   'AC_SEATER',   2,  8, 2, 13, 48, 550,  'WiFi,Charging,AC',              'Majestic,Electronic City',     'Koyambedu,Chennai Central',      'Free cancel 2h before')
        bus(orange,    'TN08-BL-C3',  'Bangalore', 'Chennai',   'LUXURY',      1, 20, 2,  4, 32, 1150, 'WiFi,AC,Charging,Snacks',       'Majestic,Hebbal',              'Koyambedu',                      'Free cancel 8h before')
        bus(neeta,     'TN08-BL-C4',  'Chennai',   'Bangalore', 'AC_SLEEPER',  1, 22, 2,  6, 36, 699,  'WiFi,Charging,Blanket',         'Koyambedu',                    'Majestic,Electronic City',       'Free cancel 6h before')
        bus(parveen,   'TN08-BL-C5',  'Chennai',   'Bangalore', 'VOLVO',       2, 21, 3,  5, 40, 849,  'WiFi,AC,Charging,Blanket,Water','Koyambedu,Chennai Central',    'Majestic',                       'Free cancel 4h before')

        # Bangalore – Hyderabad (more)
        bus(redbus_opr,'AP29-BL-H1',  'Bangalore', 'Hyderabad', 'AC_SEATER',   1, 22, 2,  8, 48, 699,  'WiFi,Charging,AC',              'Majestic,Hebbal',              'MGBS,Secunderabad',              'Free cancel 2h before')
        bus(neeta,     'AP29-BL-H2',  'Bangalore', 'Hyderabad', 'LUXURY',      2, 20, 3,  6, 32, 1199, 'WiFi,AC,Charging,Snacks,Movie', 'Majestic',                     'MGBS',                           'Free cancel 8h before')
        bus(parveen,   'AP29-BL-H3',  'Hyderabad', 'Bangalore', 'AC_SLEEPER',  1, 21, 2,  9, 36, 799,  'WiFi,Charging,Blanket',         'MGBS,LB Nagar',                'Majestic,Electronic City',       'Free cancel 6h before')
        bus(redbus_opr,'AP29-BL-H4',  'Hyderabad', 'Bangalore', 'AC_SEATER',   2,  8, 2, 16, 48, 599,  'WiFi,Charging,AC',              'MGBS',                         'Majestic',                       'Free cancel 2h before')

        # Hyderabad – Chennai (more)
        bus(vrl,       'TN23-HY-C1',  'Hyderabad', 'Chennai',   'AC_SEATER',   1, 20, 2,  8, 48, 699,  'WiFi,Charging,AC',              'MGBS,LB Nagar',                'Koyambedu',                      'Free cancel 2h before')
        bus(neeta,     'TN23-HY-C2',  'Hyderabad', 'Chennai',   'LUXURY',      2, 21, 3,  9, 32, 1099, 'WiFi,AC,Charging,Snacks',       'MGBS',                         'Koyambedu,Chennai Central',      'Free cancel 8h before')
        bus(orange,    'TN23-HY-C3',  'Chennai',   'Hyderabad', 'VOLVO',       1, 22, 2, 10, 40, 999,  'WiFi,AC,Charging,Blanket,Water','Koyambedu',                    'MGBS',                           'Free cancel 4h before')
        bus(jabbar,    'TN23-HY-C4',  'Chennai',   'Hyderabad', 'AC_SLEEPER',  2, 20, 3,  8, 36, 849,  'WiFi,Charging,Blanket',         'Koyambedu,Chennai Central',    'MGBS,Secunderabad',              'Free cancel 6h before')

        # Mumbai – Bangalore (more)
        bus(parveen,   'KA22-MB-B1',  'Mumbai',    'Bangalore', 'LUXURY',      1, 20, 2,  8, 32, 1499, 'WiFi,AC,Charging,Snacks,Movie', 'Bandra,Dadar',                 'Majestic',                       'Free cancel 12h before')
        bus(redbus_opr,'KA22-MB-B2',  'Mumbai',    'Bangalore', 'AC_SEATER',   2, 22, 3, 10, 48, 799,  'WiFi,Charging,AC',              'Dadar,Thane',                  'Majestic,Hebbal',                'Free cancel 2h before')
        bus(vrl,       'KA22-MB-B3',  'Bangalore', 'Mumbai',    'VOLVO',       1, 21, 2,  9, 40, 1149, 'WiFi,AC,Charging,Blanket',      'Majestic,Hebbal',              'Dadar,Borivali',                 'Free cancel 6h before')
        bus(jabbar,    'KA22-MB-B4',  'Bangalore', 'Mumbai',    'AC_SLEEPER',  2, 22, 3, 10, 36, 949,  'WiFi,Charging,Blanket',         'Majestic',                     'Thane,Dadar',                    'Free cancel 6h before')

        # Mumbai – Hyderabad (more)
        bus(orange,    'TS12-MB-H1',  'Mumbai',    'Hyderabad', 'LUXURY',      1, 20, 2,  8, 32, 1299, 'WiFi,AC,Charging,Snacks,Movie', 'Bandra,Dadar',                 'MGBS',                           'Free cancel 12h before')
        bus(redbus_opr,'TS12-MB-H2',  'Mumbai',    'Hyderabad', 'AC_SEATER',   2, 21, 3,  9, 48, 799,  'WiFi,Charging,AC',              'Dadar,Thane',                  'MGBS,Secunderabad',              'Free cancel 2h before')
        bus(vrl,       'TS12-MB-H3',  'Hyderabad', 'Mumbai',    'VOLVO',       1, 20, 2,  8, 40, 999,  'WiFi,AC,Charging,Blanket',      'MGBS,LB Nagar',                'Dadar,Borivali',                 'Free cancel 4h before')
        bus(neeta,     'TS12-MB-H4',  'Hyderabad', 'Mumbai',    'AC_SLEEPER',  2, 21, 3,  9, 36, 849,  'WiFi,Charging,Blanket',         'MGBS',                         'Thane,Dadar',                    'Free cancel 6h before')

        # Delhi – Mumbai (more buses)
        bus(redbus_opr,'MH01-DL-M1',  'Delhi',     'Mumbai',    'LUXURY',      1, 16, 2, 14, 32, 2199, 'WiFi,AC,Charging,Snacks,Movie', 'Connaught Place',              'Dadar,Bandra',                   'Free cancel 24h before')
        bus(orange,    'MH01-DL-M2',  'Delhi',     'Mumbai',    'AC_SEATER',   2, 18, 3, 16, 48, 1499, 'WiFi,Charging,AC',              'ISBT Kashmere Gate',           'Dadar',                          'Free cancel 6h before')
        bus(vrl,       'MH01-DL-M3',  'Mumbai',    'Delhi',     'VOLVO',       1, 18, 2, 16, 40, 1899, 'WiFi,AC,Charging,Blanket,Water','Dadar,Borivali',               'ISBT Kashmere Gate',             'Free cancel 12h before')
        bus(jabbar,    'MH01-DL-M4',  'Mumbai',    'Delhi',     'AC_SLEEPER',  2, 17, 3, 15, 36, 1699, 'WiFi,Charging,Blanket',         'Thane,Dadar',                  'Dhaula Kuan',                    'Free cancel 6h before')

        # Delhi – Pune (more)
        bus(orange,    'MH16-DL-P1',  'Delhi',     'Pune',      'LUXURY',      1, 16, 2, 15, 32, 2299, 'WiFi,AC,Charging,Snacks,Movie', 'Connaught Place',              'Shivajinagar',                   'Free cancel 24h before')
        bus(vrl,       'MH16-DL-P2',  'Delhi',     'Pune',      'AC_SEATER',   2, 18, 3, 17, 48, 1599, 'WiFi,Charging,AC',              'ISBT Kashmere Gate',           'Pune Station,Swargate',          'Free cancel 6h before')
        bus(neeta,     'MH16-DL-P3',  'Pune',      'Delhi',     'VOLVO',       1, 18, 2, 17, 40, 1949, 'WiFi,AC,Charging,Blanket',      'Shivajinagar,Swargate',        'ISBT Kashmere Gate',             'Free cancel 8h before')

        # Kolkata – Bhubaneswar (more)
        bus(redbus_opr,'OD03-KL-B1',  'Kolkata',   'Bhubaneswar','VOLVO',      1, 21, 2,  8, 40, 749,  'WiFi,AC,Charging,Blanket,Water','Esplanade',                    'Master Canteen',                 'Free cancel 4h before')
        bus(vrl,       'OD03-KL-B2',  'Kolkata',   'Bhubaneswar','AC_SEATER',  2, 20, 3,  7, 48, 549,  'WiFi,Charging,AC',              'Ultadanga,Esplanade',          'Bhubaneswar Station',            'Free cancel 2h before')
        bus(neeta,     'OD03-KL-B3',  'Bhubaneswar','Kolkata',   'AC_SLEEPER', 1, 22, 2,  9, 36, 749,  'WiFi,Charging,Blanket',         'Master Canteen',               'Esplanade,Ultadanga',            'Free cancel 6h before')

        # Pune – Goa (more)
        bus(vrl,       'GA05-PN-G1',  'Pune',      'Goa',       'VOLVO',       1, 22, 2,  7, 40, 999,  'WiFi,AC,Charging,Blanket,Water','Pune Station',                 'Panaji,Margao',                  'Free cancel 4h before')
        bus(orange,    'GA05-PN-G2',  'Pune',      'Goa',       'AC_SEATER',   2, 20, 3,  5, 48, 699,  'WiFi,Charging,AC',              'Shivajinagar',                 'Panaji',                         'Free cancel 2h before')
        bus(neeta,     'GA05-PN-G3',  'Goa',       'Pune',      'AC_SLEEPER',  1, 21, 2,  6, 36, 899,  'WiFi,Charging,Blanket',         'Panaji,Margao',                'Shivajinagar,Swargate',          'Free cancel 6h before')

    # ------------------------------------------------------------------ #
    #  HOLIDAYS                                                            #
    # ------------------------------------------------------------------ #
    def _seed_holidays(self, now):
        cat_beach,     _ = HolidayCategory.objects.get_or_create(name='Beach',     defaults={'icon': 'umbrella-beach', 'description': 'Relax on pristine beaches'})
        cat_mountain,  _ = HolidayCategory.objects.get_or_create(name='Mountains', defaults={'icon': 'mountain',       'description': 'Majestic peaks and snow'})
        cat_temple,    _ = HolidayCategory.objects.get_or_create(name='Temple',    defaults={'icon': 'place-of-worship','description': 'Spiritual and religious tours'})
        cat_hills,     _ = HolidayCategory.objects.get_or_create(name='Hills',     defaults={'icon': 'tree',            'description': 'Scenic hill stations'})
        cat_adventure, _ = HolidayCategory.objects.get_or_create(name='Adventure', defaults={'icon': 'hiking',          'description': 'Thrilling adventure activities'})
        cat_honeymoon, _ = HolidayCategory.objects.get_or_create(name='Honeymoon', defaults={'icon': 'heart',           'description': 'Romantic getaways for couples'})
        cat_wildlife,  _ = HolidayCategory.objects.get_or_create(name='Wildlife',  defaults={'icon': 'paw',             'description': 'Safari and wildlife experiences'})

        def add_pkg(title, cat, dest, days, nights, price, orig, flight, meals, rating, reviews, highlights, inclusions, exclusions, featured=True):
            pkg, _ = HolidayPackage.objects.get_or_create(title=title, defaults={
                'category': cat, 'description': highlights[0],
                'destination': dest, 'country': 'India',
                'duration_days': days, 'duration_nights': nights,
                'price_per_person': price, 'original_price': orig,
                'includes_flight': flight, 'includes_hotel': True,
                'includes_meals': meals, 'includes_transfers': True,
                'min_persons': 1, 'max_persons': 12,
                'avg_rating': rating, 'total_reviews': reviews,
                'highlights': highlights, 'inclusions': inclusions, 'exclusions': exclusions,
                'is_featured': featured, 'is_active': True,
            })
            PackageDeparture.objects.get_or_create(
                package=pkg, departure_date=(now + timedelta(days=20)).date(),
                defaults={'return_date': (now + timedelta(days=20+nights)).date(), 'available_slots': 15, 'price_per_person': price},
            )

        add_pkg('Goa Beach Holiday',        cat_beach,    'Goa',          5, 4, 8999,  11999, False, True,  4.5,  89, ['Sun, sand & seafood in North Goa'],            ['3N hotel','Breakfast','Transfers'],                  ['Flights'])
        add_pkg('Goa Beach Getaway',        cat_beach,    'Goa',          5, 4, 14999, 18999, True,  True,  4.4,  72, ['Private beach access','Sunset cruise'],         ['Flights','4N hotel','Breakfast'],                    ['Personal expenses'])
        add_pkg('Andaman Island Escape',    cat_beach,    'Andaman',      6, 5, 18999, 24999, True,  True,  4.7, 134, ['Radhanagar Beach','Snorkeling at Havelock'],    ['Flights','5N resort','All meals'],                   ['Personal expenses'])
        add_pkg('Lakshadweep Coral Tour',   cat_beach,    'Lakshadweep',  5, 4, 22999, 29999, True,  True,  4.8,  56, ['Coral reef snorkeling','Glass-bottom boat'],    ['Flights','4N beach resort','All meals'],             ['Personal expenses'])
        add_pkg('Puri Beach & Konark',      cat_beach,    'Puri',         4, 3, 7499,   9499, False, True,  4.2,  98, ['Puri beach sunrise','Konark Sun Temple'],       ['3N hotel','Breakfast','Cab sightseeing'],            ['Flights/train'])

        add_pkg('Manali Snow Adventure',    cat_mountain, 'Manali',       5, 4, 12999, 16999, False, True,  4.6, 112, ['Rohtang Pass','Solang Valley snow'],            ['4N hotel','Breakfast & dinner','Cab'],               ['Flights'])
        add_pkg('Leh Ladakh Road Trip',     cat_mountain, 'Leh Ladakh',   8, 7, 24999, 31999, True,  True,  4.8,  98, ['Pangong Lake','Khardungla Pass','Nubra Valley'],['Flights','7N camps/hotels','All meals'],             ['Personal expenses'])
        add_pkg('Kashmir Valley Tour',      cat_mountain, 'Kashmir',      6, 5, 19999, 25999, True,  True,  4.7, 156, ['Dal Lake shikara','Gulmarg gondola','Pahalgam'], ['Flights','5N houseboat+hotel','Breakfast'],          ['Personal expenses'])
        add_pkg('Kedarnath Trek',           cat_mountain, 'Kedarnath',    5, 4, 14999, 18999, False, True,  4.7,  87, ['Kedarnath temple trek','Gaurikund','Chorabari'], ['4N camps/hotels','All meals','Guide'],               ['Personal travel to Haridwar'])
        add_pkg('Auli Ski Adventure',       cat_mountain, 'Auli',         4, 3, 16999, 21999, False, True,  4.6,  64, ['Ski slopes','Ropeway ride','Gorson Bugyal trek'],['3N hotel','Breakfast & dinner','Ski equipment'],    ['Travel to Joshimath'])

        add_pkg('Varanasi Spiritual Tour',  cat_temple,   'Varanasi',     4, 3, 7499,   9499, False, True,  4.4,  67, ['Ganga Aarti','Kashi Vishwanath darshan'],       ['3N heritage hotel','Breakfast','Boat ride'],         ['Flights'])
        add_pkg('Tirupati & Shirdi Darshan',cat_temple,   'Tirupati',     5, 4, 9999,  12999, True,  True,  4.3,  54, ['Tirupati VIP darshan','Shirdi Sai Baba'],       ['Flights','4N hotel','All meals'],                    ['Personal expenses'])
        add_pkg('Char Dham Yatra',          cat_temple,   'Uttarakhand', 12,11, 34999, 44999, True,  True,  4.6,  43, ['Kedarnath','Badrinath','Gangotri','Yamunotri'],  ['Flights','11N hotels','All meals','Heli option'],    ['Personal expenses'])
        add_pkg('Amritsar Golden Temple',   cat_temple,   'Amritsar',     3, 2, 5499,   6999, False, True,  4.6, 124, ['Golden Temple darshan','Wagah Border ceremony'], ['2N hotel','Breakfast','Local sightseeing'],         ['Travel to Amritsar'])
        add_pkg('Mathura Vrindavan Tour',   cat_temple,   'Mathura',      3, 2, 4999,   6499, False, True,  4.3,  89, ['Krishna Janmabhoomi','ISKCON temple','Holi'],    ['2N hotel','Breakfast','Cab sightseeing'],            ['Personal expenses'])

        add_pkg('Shimla & Kullu Valley',    cat_hills,    'Shimla',       4, 3, 10499, 13499, False, True,  4.5,  93, ['Toy train ride','Mall Road','Kufri snow point'], ['3N hotel','Breakfast & dinner','Sightseeing'],       ['Flights/train'])
        add_pkg('Ooty & Kodaikanal Hills',  cat_hills,    'Ooty',         5, 4, 11499, 14499, False, True,  4.4,  76, ['Nilgiri Railway','Kodaikanal Lake boating'],    ['4N hotel','Breakfast','Cab transfers'],              ['Flights'])
        add_pkg('Darjeeling Tea Tour',      cat_hills,    'Darjeeling',   4, 3, 9499,  12499, False, True,  4.5,  88, ['Toy train joyride','Tea garden','Tiger Hill'],   ['3N hotel','Breakfast','Local sightseeing'],         ['Flights/train'])
        add_pkg('Mussoorie Hill Retreat',   cat_hills,    'Mussoorie',    3, 2, 7999,  10499, False, True,  4.3, 102, ['Kempty Falls','Mall Road','Lal Tibba view'],     ['2N hotel','Breakfast & dinner','Sightseeing'],       ['Travel to Dehradun'])
        add_pkg('Coorg Coffee Hills',       cat_hills,    'Coorg',        4, 3, 10999, 13999, False, True,  4.6,  78, ['Coffee estate walk','Abbey Falls','Elephant camp'],['3N resort','Breakfast & dinner','Cab'],            ['Flights'])

        add_pkg('Rishikesh Adventure Camp', cat_adventure,'Rishikesh',    3, 2, 5999,   7999, False, True,  4.7, 145, ['Grade 3-4 river rafting','Bungee 83m','Camping'],['2N riverside camp','All meals','Rafting & bungee'],  ['Travel to Rishikesh'])
        add_pkg('Spiti Valley Expedition',  cat_adventure,'Spiti Valley', 8, 7, 22999, 28999, False, True,  4.8,  62, ['Key Monastery','Chandratal Lake','High passes'], ['7N camps/guesthouses','All meals','4x4 cab'],       ['Travel to Shimla'])
        add_pkg('Meghalaya Adventure',      cat_adventure,'Meghalaya',    6, 5, 16999, 21999, True,  True,  4.6,  51, ['Living root bridges','Caving Mawsmai','Dawki'],  ['Flights','5N hotel','Breakfast','Transfers'],        ['Personal expenses'])
        add_pkg('Chopta Tungnath Trek',     cat_adventure,'Chopta',       4, 3, 8999,  11999, False, True,  4.7,  74, ['Tungnath highest Shiva temple','Chandrashila'],  ['3N camps','All meals','Guide & permits'],            ['Travel to Rishikesh'])
        add_pkg('Hampi & Badami Explorer',  cat_adventure,'Hampi',        5, 4, 10999, 13999, False, True,  4.4,  59, ['Hampi ruins','Badami cave temples','Boulder hop'],['4N hotel','Breakfast','Cab sightseeing'],           ['Flights'])

        add_pkg('Kerala Honeymoon Special', cat_honeymoon,'Kerala',       6, 5, 17999, 22999, True,  True,  4.8, 203, ['Houseboat stay Alleppey','Munnar tea estates'],  ['Flights','5N hotel+houseboat','All meals','Decor'],  ['Alcohol'])
        add_pkg('Maldives Honeymoon',       cat_honeymoon,'Maldives',     5, 4, 54999, 69999, True,  True,  4.9,  89, ['Water villa stay','Snorkeling','Candle dinner'], ['Flights','4N water villa','All meals','Sunset cruise'],['Personal expenses'])
        add_pkg('Coorg Romantic Retreat',   cat_honeymoon,'Coorg',        4, 3, 11999, 15999, False, True,  4.6, 112, ['Coffee estate walk','Abbey Falls','Couple spa'],  ['3N resort','Breakfast & dinner','Transfers'],       ['Flights'])
        add_pkg('Andaman Honeymoon Bliss',  cat_honeymoon,'Andaman',      6, 5, 24999, 31999, True,  True,  4.8,  77, ['Radhanagar beach sunset','Havelock island','Spa'],['Flights','5N beach resort','All meals','Decor'],    ['Personal expenses'])
        add_pkg('Shimla Manali Honeymoon',  cat_honeymoon,'Shimla',       7, 6, 19999, 25999, False, True,  4.5,  94, ['Snow point visit','Rohtang Pass','Mall Road'],   ['6N hotels','All meals','Cab transfers','Decor'],    ['Train/flight tickets'])

        add_pkg('Jim Corbett Safari',       cat_wildlife, 'Jim Corbett',  3, 2, 8499,  10999, False, True,  4.6,  88, ['Morning & evening jeep safari','Bird watching'], ['2N jungle resort','All meals','Safari & park entry'],['Travel to Ramnagar'])
        add_pkg('Ranthambore Tiger Safari',  cat_wildlife, 'Ranthambore', 3, 2, 9499,  12499, False, True,  4.7,  74, ['Tiger spotting safari','Ranthambore fort'],     ['2N jungle resort','All meals','Safari charges'],    ['Personal expenses'])
        add_pkg('Kaziranga Rhino Safari',   cat_wildlife, 'Kaziranga',    4, 3, 13999, 17999, True,  True,  4.7,  63, ['One-horned rhino safari','Elephant ride'],      ['Flights','3N forest lodge','All meals','Safari'],   ['Personal expenses'])
        add_pkg('Sundarbans Tiger Reserve', cat_wildlife, 'Sundarbans',   3, 2, 9999,  12999, False, True,  4.5,  52, ['Boat safari in mangroves','Tiger spotting'],     ['2N eco-resort','All meals','Boat safari'],          ['Travel to Kolkata'])

    # ------------------------------------------------------------------ #
    #  PROMO CODES                                                         #
    # ------------------------------------------------------------------ #
    def _seed_promos(self, now):
        PromoCode.objects.get_or_create(code='FIRST500', defaults={
            'description': 'Flat ₹500 off on your first booking',
            'discount_type': 'FLAT', 'discount_value': 500, 'min_booking_amount': 2000,
            'valid_from': now - timedelta(days=1), 'valid_to': now + timedelta(days=365),
            'usage_limit': 10000, 'applicable_on': 'ALL',
        })
        PromoCode.objects.get_or_create(code='FLY10', defaults={
            'description': '10% off on flight bookings, up to ₹1000',
            'discount_type': 'PERCENT', 'discount_value': 10, 'max_discount': 1000,
            'min_booking_amount': 3000,
            'valid_from': now - timedelta(days=1), 'valid_to': now + timedelta(days=365),
            'usage_limit': 10000, 'applicable_on': 'FLIGHT',
        })
        PromoCode.objects.get_or_create(code='HOTEL20', defaults={
            'description': '20% off on hotel bookings, up to ₹2000',
            'discount_type': 'PERCENT', 'discount_value': 20, 'max_discount': 2000,
            'min_booking_amount': 4000,
            'valid_from': now - timedelta(days=1), 'valid_to': now + timedelta(days=365),
            'usage_limit': 10000, 'applicable_on': 'HOTEL',
        })
        PromoCode.objects.get_or_create(code='HOL15', defaults={
            'description': '15% off on holiday packages, up to ₹3000',
            'discount_type': 'PERCENT', 'discount_value': 15, 'max_discount': 3000,
            'min_booking_amount': 10000,
            'valid_from': now - timedelta(days=1), 'valid_to': now + timedelta(days=365),
            'usage_limit': 5000, 'applicable_on': 'HOLIDAY',
        })
