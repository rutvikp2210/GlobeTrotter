from rest_framework import serializers
from .models import HolidayPackage, HolidayCategory, PackageImage, PackageDeparture


class HolidayCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = HolidayCategory
        fields = '__all__'


class PackageImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = PackageImage
        fields = '__all__'


class PackageDepartureSerializer(serializers.ModelSerializer):
    class Meta:
        model = PackageDeparture
        fields = '__all__'


class HolidayPackageListSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    discount_percent = serializers.ReadOnlyField()

    class Meta:
        model = HolidayPackage
        fields = ['id', 'title', 'destination', 'country', 'category_name', 'duration_days',
                  'duration_nights', 'price_per_person', 'original_price', 'discount_percent',
                  'includes_flight', 'includes_hotel', 'thumbnail', 'avg_rating', 'total_reviews',
                  'is_featured', 'highlights']


class HolidayPackageDetailSerializer(serializers.ModelSerializer):
    category = HolidayCategorySerializer(read_only=True)
    images = PackageImageSerializer(many=True, read_only=True)
    departures = PackageDepartureSerializer(many=True, read_only=True)
    discount_percent = serializers.ReadOnlyField()

    class Meta:
        model = HolidayPackage
        fields = '__all__'
