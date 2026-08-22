from django.urls import path
from .views import (AirportListView, AirlineListView, FlightSearchView,
                    FlightDetailView, FlightSeatsView, PopularRoutesView)

urlpatterns = [
    path('airports/', AirportListView.as_view(), name='airports'),
    path('airlines/', AirlineListView.as_view(), name='airlines'),
    path('search/', FlightSearchView.as_view(), name='flight-search'),
    path('<int:pk>/', FlightDetailView.as_view(), name='flight-detail'),
    path('<int:flight_id>/seats/', FlightSeatsView.as_view(), name='flight-seats'),
    path('popular-routes/', PopularRoutesView.as_view(), name='popular-routes'),
]
