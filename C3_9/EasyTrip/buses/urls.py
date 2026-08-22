from django.urls import path
from .views import BusSearchView, BusDetailView, BusSeatsView

urlpatterns = [
    path('search/', BusSearchView.as_view(), name='bus-search'),
    path('<int:pk>/', BusDetailView.as_view(), name='bus-detail'),
    path('<int:bus_id>/seats/', BusSeatsView.as_view(), name='bus-seats'),
]
