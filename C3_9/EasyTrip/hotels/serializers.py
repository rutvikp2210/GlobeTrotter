from rest_framework import serializers
from .models import Hotel, HotelImage, RoomType, HotelAmenity, HotelOffer


HOTEL_IMAGES = {
    # Specific hotels
    'The Leela Goa':              'https://images.unsplash.com/photo-1582719508461-905c673771fd?w=600&q=80',
    'Cidade de Goa':              'https://images.unsplash.com/photo-1559628376-f3fe5f782a2e?w=600&q=80',
    'Sunset Beach Resort':        'https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=600&q=80',
    'Goa Marriott Resort':        'https://images.unsplash.com/photo-1566073771259-6a8506099945?w=600&q=80',
    'Taj Mahal Palace':           'https://images.unsplash.com/photo-1542314831-068cd1dbfeeb?w=600&q=80',
    'The Oberoi Mumbai':          'https://images.unsplash.com/photo-1571896349842-33c89424de2d?w=600&q=80',
    'Trident Nariman Point':      'https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?w=600&q=80',
    'Hotel Residency':            'https://images.unsplash.com/photo-1455587734955-081b22074882?w=600&q=80',
    'The Imperial New Delhi':     'https://images.unsplash.com/photo-1551882547-ff40c63fe5fa?w=600&q=80',
    'ITC Maurya Delhi':           'https://images.unsplash.com/photo-1578683010236-d716f9a3f461?w=600&q=80',
    'The Lalit New Delhi':        'https://images.unsplash.com/photo-1564501049412-61c2a3083791?w=600&q=80',
    'Hotel Broadway':             'https://images.unsplash.com/photo-1445019980597-93fa8acb246c?w=600&q=80',
    'The Oberoi Rajvilas':        'https://images.unsplash.com/photo-1611892440504-42a792e24d32?w=600&q=80',
    'Rambagh Palace':             'https://images.unsplash.com/photo-1603392069494-9fa7f4600a55?w=600&q=80',
    'Trident Jaipur':             'https://images.unsplash.com/photo-1519167758481-83f550bb49b3?w=600&q=80',
    'Hotel Pearl Palace':         'https://images.unsplash.com/photo-1525596662741-e94ff9f26de1?w=600&q=80',
    'The Leela Palace Bangalore': 'https://images.unsplash.com/photo-1618773928121-c32242e63f39?w=600&q=80',
    'ITC Gardenia Bangalore':     'https://images.unsplash.com/photo-1496417263034-38ec4f0b665a?w=600&q=80',
    'Taj MG Road Bangalore':      'https://images.unsplash.com/photo-1568084680786-a84f91d1153c?w=600&q=80',
    'Lemon Tree Bangalore':       'https://images.unsplash.com/photo-1522771739844-6a9f6d5f14af?w=600&q=80',
    'Snow Valley Resort Manali':  'https://images.unsplash.com/photo-1626621341517-bbf3d9990a23?w=600&q=80',
    'The Orchard Greens Manali':  'https://images.unsplash.com/photo-1597150730853-0b5c9d892db8?w=600&q=80',
    'Solang Valley Resort':       'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=600&q=80',
    'Brijrama Palace Varanasi':   'https://images.unsplash.com/photo-1561361058-c24cecae35ca?w=600&q=80',
    'Hotel Surya Varanasi':       'https://images.unsplash.com/photo-1602002418082-a4443e081dd1?w=600&q=80',
    'Kumarakom Lake Resort':      'https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?w=600&q=80',
    'Kovalam Beach Resort':       'https://images.unsplash.com/photo-1514282401047-d79a71a590e8?w=600&q=80',
    'Conrad Pune':                'https://images.unsplash.com/photo-1551882547-ff40c63fe5fa?w=600&q=80',
}

# Fallback by city
CITY_IMAGES = {
    'Goa':       'https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?w=600&q=80',
    'Mumbai':    'https://images.unsplash.com/photo-1570168007204-dfb528c6958f?w=600&q=80',
    'Delhi':     'https://images.unsplash.com/photo-1587474260584-136574528ed5?w=600&q=80',
    'Jaipur':    'https://images.unsplash.com/photo-1477587458883-47145ed94245?w=600&q=80',
    'Manali':    'https://images.unsplash.com/photo-1626621341517-bbf3d9990a23?w=600&q=80',
    'Bangalore': 'https://images.unsplash.com/photo-1596176530529-78163a4f7af2?w=600&q=80',
    'Varanasi':  'https://images.unsplash.com/photo-1561361058-c24cecae35ca?w=600&q=80',
    'Pune':      'https://images.unsplash.com/photo-1558611848-73f7eb4001a1?w=600&q=80',
    'Kerala':    'https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?w=600&q=80',
    'Kumarakom': 'https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?w=600&q=80',
    'Kovalam':   'https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=600&q=80',
}

DEFAULT_HOTEL_IMG = 'https://images.unsplash.com/photo-1566073771259-6a8506099945?w=600&q=80'


def get_hotel_image(hotel):
    """Return an image URL for a hotel — specific > city > default."""
    if hotel.thumbnail:
        return hotel.thumbnail
    return (
        HOTEL_IMAGES.get(hotel.name) or
        CITY_IMAGES.get(hotel.city) or
        DEFAULT_HOTEL_IMG
    )


class HotelAmenitySerializer(serializers.ModelSerializer):
    class Meta:
        model = HotelAmenity
        fields = '__all__'


class HotelImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = HotelImage
        fields = '__all__'


class RoomTypeSerializer(serializers.ModelSerializer):
    amenities = HotelAmenitySerializer(many=True, read_only=True)

    class Meta:
        model = RoomType
        fields = '__all__'


class HotelOfferSerializer(serializers.ModelSerializer):
    class Meta:
        model = HotelOffer
        fields = '__all__'


class HotelListSerializer(serializers.ModelSerializer):
    min_price  = serializers.SerializerMethodField()
    thumbnail  = serializers.SerializerMethodField()

    class Meta:
        model = Hotel
        fields = ['id', 'name', 'property_type', 'star_rating', 'city', 'state',
                  'address', 'thumbnail', 'avg_rating', 'total_reviews', 'min_price']

    def get_min_price(self, obj):
        room = obj.room_types.filter(is_active=True, available_rooms__gt=0).order_by('price_per_night').first()
        return room.price_per_night if room else None

    def get_thumbnail(self, obj):
        return get_hotel_image(obj)


class HotelDetailSerializer(serializers.ModelSerializer):
    amenities  = HotelAmenitySerializer(many=True, read_only=True)
    images     = HotelImageSerializer(many=True, read_only=True)
    room_types = RoomTypeSerializer(many=True, read_only=True)
    offers     = HotelOfferSerializer(many=True, read_only=True)
    thumbnail  = serializers.SerializerMethodField()

    def get_thumbnail(self, obj):
        return get_hotel_image(obj)

    class Meta:
        model = Hotel
        fields = '__all__'
