from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TripViewSet, TripStopViewSet, ActivityViewSet, TripBudgetViewSet

router = DefaultRouter()
router.register(r'trips', TripViewSet, basename='trip')

app_name = 'itinerary'

trip_stop_list = TripStopViewSet.as_view({'get': 'list', 'post': 'create'})
trip_stop_detail = TripStopViewSet.as_view({
    'get': 'retrieve', 'put': 'update', 'patch': 'partial_update', 'delete': 'destroy',
})
activity_list = ActivityViewSet.as_view({'get': 'list', 'post': 'create'})
activity_detail = ActivityViewSet.as_view({
    'get': 'retrieve', 'put': 'update', 'patch': 'partial_update', 'delete': 'destroy',
})
budget_detail = TripBudgetViewSet.as_view({
    'get': 'retrieve', 'put': 'update', 'patch': 'partial_update',
})

urlpatterns = [
    path('', include(router.urls)),
    path('trips/<int:trip_pk>/stops/', trip_stop_list, name='trip-stop-list'),
    path('trips/<int:trip_pk>/stops/<int:pk>/', trip_stop_detail, name='trip-stop-detail'),
    path('trips/<int:trip_pk>/stops/<int:stop_pk>/activities/', activity_list, name='activity-list'),
    path('trips/<int:trip_pk>/stops/<int:stop_pk>/activities/<int:pk>/', activity_detail, name='activity-detail'),
    path('trips/<int:trip_pk>/budget/', budget_detail, name='trip-budget'),
]
