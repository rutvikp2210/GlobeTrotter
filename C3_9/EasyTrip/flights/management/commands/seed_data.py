"""
Management command to seed sample data.
Run: python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta, date
import random


class Command(BaseCommand):
    help = 'Seed sample data for the travel app'

    def handle(self, *args, **kwargs):
        self.seed_airports()
        self.seed_airlines()
        self.seed_flights()
        self.seed_hotels()
        self.seed_buses()
        self.seed_trains()
        self.seed_holidays()
        self.seed_promos()
        self.stdout.write(self.style.SUCCESS('Sample data seeded successfully!'))

    def seed_airports(self):
        from flights.models import Airport
        airports = [
            ('DEL', 'Indira Gandhi International Airport', 'Delhi', 'Delhi'),
            ('BOM', 'Chhatrapati Shivaji Maharaj International Airport', 'Mumbai', 'Maharashtra'),
            ('BLR', 'Kempegowda International Airport', 'Bangalore', 'Karnataka'),
            ('MAA', 'Chennai International Airport', 'Chennai', 'Tamil Nadu'),
            ('CCU', 'Netaji Subhash Chandra Bose International Airport', 'Kolkata', 'West Bengal'),
            ('HYD', 'Rajiv Gandhi International Airport', 'Hyderabad', 'Telangana'),
            ('GOI', 'Goa International Airport', 'Goa', 'Goa'),
            ('JAI', 'Jaipur International Airport', 'Jaipur', 'Rajasthan'),
            ('AMD', 'Sardar Vallabhbhai Patel International Airport', 'Ahmedabad', 'Gujarat'),
            ('PNQ', 'Pune Airport', 'Pune', 'Maharashtra'),
        ]
        for code, name, city, state in airports:
            Airport.objects.get_or_create(code=code, defaults={'name': name, 'city': city, 'state': state})
        self.stdout.write('  Airports seeded.')

    def seed_airlines(self):
        from flights.models import Airline
        airlines = [
            ('AI', 'Air India'),
            ('6E', 'IndiGo'),
            ('SG', 'SpiceJet'),
            ('G8', 'Go First'),
            ('UK', 'Vistara'),
            ('I5', 'Air Asia India'),
        ]
        for code, name in airlines:
            Airline.objects.get_or_create(code=code, defaults={'name': name})
        self.stdout.write('  Airlines seeded.')

    def seed_flights(self):
        from flights.models import Flight, Airport, Airline
        routes = [
            ('DEL', 'BOM'), ('BOM', 'DEL'), ('DEL', 'BLR'), ('BLR', 'DEL'),
            ('BOM', 'GOI'), ('DEL', 'GOI'), ('MAA', 'HYD'), ('CCU', 'DEL'),
        ]
        airlines = list(Airline.objects.all())
        for origin_code, dest_code in routes:
            try:
                origin = Airport.objects.get(code=origin_code)
                dest = Airport.objects.get(code=dest_code)
                airline = random.choice(airlines)
                dep = timezone.now() + timedelta(days=random.randint(1, 30), hours=random.randint(0, 23))
                arr = dep + timedelta(hours=random.randint(2, 4))
                price = random.randint(1500, 8000)
                Flight.objects.get_or_create(
                    flight_number=f"{airline.code}{random.randint(100, 999)}",
                    departure_time=dep,
                    defaults={
                        'airline': airline, 'origin': origin, 'destination': dest,
                        'arrival_time': arr, 'base_price': price, 'current_price': price,
                        'available_seats': random.randint(20, 100),
                        'is_refundable': random.choice([True, False]),
                    }
                )
            except Exception:
                pass
        self.stdout.write('  Flights seeded.')

    def seed_hotels(self):
        from hotels.models import Hotel, RoomType, HotelAmenity
        amenities = ['WiFi', 'Pool', 'Gym', 'Spa', 'Restaurant', 'AC', 'Parking', 'Bar']
        amenity_objs = []
        for a in amenities:
            obj, _ = HotelAmenity.objects.get_or_create(name=a)
            amenity_objs.append(obj)

        hotels = [
            ('The Taj Mahal Palace', 'Mumbai', 'Maharashtra', 5),
            ('ITC Maurya', 'Delhi', 'Delhi', 5),
            ('Leela Palace', 'Bangalore', 'Karnataka', 5),
            ('Marriott Goa', 'Goa', 'Goa', 4),
            ('Holiday Inn Jaipur', 'Jaipur', 'Rajasthan', 3),
            ('OYO Rooms Pune', 'Pune', 'Maharashtra', 2),
        ]
        for name, city, state, stars in hotels:
            hotel, created = Hotel.objects.get_or_create(
                name=name,
                defaults={'city': city, 'state': state, 'star_rating': stars,
                          'description': f'Luxury stay in {city}', 'address': f'{city}, {state}'}
            )
            if created:
                hotel.amenities.set(random.sample(amenity_objs, 4))
                RoomType.objects.create(
                    hotel=hotel, name='Standard Room', price_per_night=random.randint(1000, 5000),
                    max_occupancy=2, available_rooms=10
                )
                RoomType.objects.create(
                    hotel=hotel, name='Deluxe Room', price_per_night=random.randint(5000, 15000),
                    max_occupancy=3, available_rooms=5
                )
        self.stdout.write('  Hotels seeded.')

    def seed_buses(self):
        from buses.models import BusOperator, Bus
        operator, _ = BusOperator.objects.get_or_create(name='RedBus Express', defaults={'rating': 4.2})
        routes = [('Delhi', 'Jaipur'), ('Mumbai', 'Pune'), ('Bangalore', 'Chennai'), ('Delhi', 'Agra')]
        for origin, dest in routes:
            dep = timezone.now() + timedelta(days=random.randint(1, 10), hours=random.randint(18, 23))
            arr = dep + timedelta(hours=random.randint(4, 8))
            Bus.objects.get_or_create(
                bus_number=f"BUS{random.randint(100, 999)}",
                defaults={
                    'operator': operator, 'bus_type': 'AC_SEATER',
                    'origin_city': origin, 'destination_city': dest,
                    'departure_time': dep, 'arrival_time': arr,
                    'price': random.randint(300, 900), 'available_seats': 30,
                    'amenities': ['WiFi', 'AC', 'Charging Point'],
                    'boarding_points': [f'{origin} Bus Stand'],
                    'dropping_points': [f'{dest} Bus Stand'],
                }
            )
        self.stdout.write('  Buses seeded.')

    def seed_trains(self):
        from trains.models import TrainStation, Train, TrainClass
        stations = [
            ('NDLS', 'New Delhi Railway Station', 'Delhi', 'Delhi'),
            ('CSTM', 'Chhatrapati Shivaji Terminus', 'Mumbai', 'Maharashtra'),
            ('SBC', 'KSR Bengaluru City Junction', 'Bangalore', 'Karnataka'),
        ]
        for code, name, city, state in stations:
            TrainStation.objects.get_or_create(code=code, defaults={'name': name, 'city': city, 'state': state})

        ndls = TrainStation.objects.get(code='NDLS')
        cstm = TrainStation.objects.get(code='CSTM')
        train, created = Train.objects.get_or_create(
            train_number='12951',
            defaults={
                'name': 'Mumbai Rajdhani', 'train_type': 'RAJDHANI',
                'origin': ndls, 'destination': cstm,
                'departure_time': '16:00', 'arrival_time': '08:15', 'runs_on': '1234567'
            }
        )
        if created:
            TrainClass.objects.create(train=train, class_code='3A', total_seats=72, available_seats=50, price=1550)
            TrainClass.objects.create(train=train, class_code='2A', total_seats=46, available_seats=30, price=2100)
            TrainClass.objects.create(train=train, class_code='1A', total_seats=24, available_seats=15, price=3500)
        self.stdout.write('  Trains seeded.')

    def seed_holidays(self):
        from holidays.models import HolidayPackage, HolidayCategory, PackageDeparture
        cat, _ = HolidayCategory.objects.get_or_create(name='Beach')
        pkg, created = HolidayPackage.objects.get_or_create(
            title='Goa Beach Holiday',
            defaults={
                'destination': 'Goa', 'category': cat, 'duration_days': 4, 'duration_nights': 3,
                'price_per_person': 8999, 'original_price': 12000,
                'description': 'Enjoy the sun, sand and sea in Goa.',
                'includes_hotel': True, 'includes_flight': True, 'is_featured': True,
                'highlights': ['Private Beach', 'Water Sports', 'Sunset Cruise'],
                'itinerary': [
                    {'day': 1, 'title': 'Arrival & Check-in', 'description': 'Arrive in Goa and check into hotel'},
                    {'day': 2, 'title': 'North Goa Beaches', 'description': 'Visit Calangute, Baga, and Anjuna'},
                    {'day': 3, 'title': 'Water Sports & Cruise', 'description': 'Enjoy water sports and sunset cruise'},
                    {'day': 4, 'title': 'Departure', 'description': 'Check-out and depart'},
                ],
                'inclusions': ['Hotel Stay', 'Breakfast', 'Airport Transfers', 'Sightseeing'],
                'exclusions': ['Lunch/Dinner', 'Personal Expenses', 'Travel Insurance'],
            }
        )
        if created:
            PackageDeparture.objects.create(
                package=pkg,
                departure_date=date.today() + timedelta(days=15),
                return_date=date.today() + timedelta(days=19),
                available_slots=10, price_per_person=8999
            )
        self.stdout.write('  Holidays seeded.')

    def seed_promos(self):
        from bookings.models import PromoCode
        promos = [
            ('FIRST100', 'Get ₹100 off on your first booking', 'FIXED', 100, None, 500),
            ('MMTSALE20', '20% off up to ₹500', 'PERCENT', 20, 500, 1000),
            ('FLYDEAL', '15% off on flights', 'PERCENT', 15, 300, 2000),
        ]
        now = timezone.now()
        for code, desc, dtype, val, max_d, min_amt in promos:
            PromoCode.objects.get_or_create(
                code=code,
                defaults={
                    'description': desc, 'discount_type': dtype, 'discount_value': val,
                    'max_discount': max_d, 'min_booking_amount': min_amt,
                    'valid_from': now, 'valid_to': now + timedelta(days=90),
                    'usage_limit': 1000, 'applicable_on': 'ALL'
                }
            )
        self.stdout.write('  Promo codes seeded.')
