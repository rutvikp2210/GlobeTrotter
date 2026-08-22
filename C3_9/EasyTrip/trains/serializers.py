from rest_framework import serializers
from .models import TrainStation, Train, TrainClass, TrainSchedule


class TrainStationSerializer(serializers.ModelSerializer):
    class Meta:
        model = TrainStation
        fields = '__all__'


class TrainClassSerializer(serializers.ModelSerializer):
    class Meta:
        model = TrainClass
        fields = '__all__'


class TrainScheduleSerializer(serializers.ModelSerializer):
    station = TrainStationSerializer(read_only=True)

    class Meta:
        model = TrainSchedule
        fields = '__all__'


class TrainSerializer(serializers.ModelSerializer):
    origin = TrainStationSerializer(read_only=True)
    destination = TrainStationSerializer(read_only=True)
    classes = TrainClassSerializer(many=True, read_only=True)
    schedule = TrainScheduleSerializer(many=True, read_only=True)

    class Meta:
        model = Train
        fields = '__all__'


class TrainListSerializer(serializers.ModelSerializer):
    origin_name = serializers.CharField(source='origin.name', read_only=True)
    origin_code = serializers.CharField(source='origin.code', read_only=True)
    destination_name = serializers.CharField(source='destination.name', read_only=True)
    destination_code = serializers.CharField(source='destination.code', read_only=True)
    classes = TrainClassSerializer(many=True, read_only=True)

    class Meta:
        model = Train
        fields = ['id', 'train_number', 'name', 'train_type', 'origin_name', 'origin_code',
                  'destination_name', 'destination_code', 'departure_time', 'arrival_time',
                  'runs_on', 'classes']
