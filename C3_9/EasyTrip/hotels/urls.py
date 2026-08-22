from django.urls import path
from .views import (HotelSearchView, HotelDetailView, RoomTypeListView,
                    AmenityListView, PopularDestinationsView)

urlpatterns = [
    path('search/', HotelSearchView.as_view(), name='hotel-search'),
    path('<int:pk>/', HotelDetailView.as_view(), name='hotel-detail'),
    path('<int:hotel_id>/rooms/', RoomTypeListView.as_view(), name='hotel-rooms'),
    path('amenities/', AmenityListView.as_view(), name='amenities'),
    path('popular-destinations/', PopularDestinationsView.as_view(), name='popular-destinations'),
]
