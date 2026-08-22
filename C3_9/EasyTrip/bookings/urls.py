from django.urls import path
from .views import (
    BookingListView, BookingDetailView,
    CreateFlightBookingView, CreateHotelBookingView,
    CreateTrainBookingView, CreateBusBookingView,
    CreateHolidayBookingView, CancelBookingView,
    ValidatePromoCodeView, PromoCodeListView,
)

urlpatterns = [
    # These specific paths MUST come before the generic <str:booking_id>/ catch-all
    path('flight/create/',   CreateFlightBookingView.as_view(),  name='create-flight-booking'),
    path('hotel/create/',    CreateHotelBookingView.as_view(),   name='create-hotel-booking'),
    path('train/create/',    CreateTrainBookingView.as_view(),   name='create-train-booking'),
    path('bus/create/',      CreateBusBookingView.as_view(),     name='create-bus-booking'),
    path('holiday/create/',  CreateHolidayBookingView.as_view(), name='create-holiday-booking'),
    path('promo/validate/',  ValidatePromoCodeView.as_view(),    name='validate-promo'),
    path('promo/list/',      PromoCodeListView.as_view(),        name='promo-list'),
    # Generic booking routes
    path('',                 BookingListView.as_view(),          name='booking-list'),
    path('<str:booking_id>/cancel/', CancelBookingView.as_view(), name='cancel-booking'),
    path('<str:booking_id>/', BookingDetailView.as_view(),       name='booking-detail'),
]
