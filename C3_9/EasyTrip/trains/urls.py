from django.urls import path
from .views import TrainStationListView, TrainSearchView, TrainDetailView

urlpatterns = [
    path('stations/', TrainStationListView.as_view(), name='train-stations'),
    path('search/', TrainSearchView.as_view(), name='train-search'),
    path('<int:pk>/', TrainDetailView.as_view(), name='train-detail'),
]
