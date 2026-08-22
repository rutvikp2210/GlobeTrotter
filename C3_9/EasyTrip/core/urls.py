from django.urls import path
from . import views

urlpatterns = [
    path('',                        views.home,                name='home'),
    # Auth
    path('login/',                  views.login_page,          name='login'),
    path('register/',               views.register_page,       name='register'),
    path('profile/',                views.profile_page,        name='profile'),
    # Flights
    path('flights/',                views.flight_search_page,  name='flights'),
    # Hotels
    path('hotels/',                 views.hotel_search_page,   name='hotels'),
    path('hotels/<int:pk>/',        views.hotel_detail_page,   name='hotel-detail-page'),
    # Trains
    path('trains/',                 views.train_search_page,   name='trains'),
    # Buses
    path('buses/',                  views.bus_search_page,     name='buses'),
    # Holidays
    path('holidays/',               views.holiday_list_page,   name='holidays'),
    path('holidays/<int:pk>/',      views.holiday_detail_page, name='holiday-detail-page'),
    # Bookings
    path('bookings/',                    views.bookings_page,        name='bookings'),
    path('bookings/<str:booking_id>/',   views.booking_detail_page,  name='booking-detail-page'),
    # Payment
    path('payment/<str:booking_id>/',    views.payment_page,         name='payment'),
    # Static info pages
    path('about/',        views.static_page, {'page': 'about'},        name='about'),
    path('contact/',      views.static_page, {'page': 'contact'},      name='contact'),
    path('faq/',          views.static_page, {'page': 'faq'},          name='faq'),
    path('terms/',        views.static_page, {'page': 'terms'},        name='terms'),
    path('privacy/',      views.static_page, {'page': 'privacy'},      name='privacy'),
    path('cancellation/', views.static_page, {'page': 'cancellation'}, name='cancellation'),
]
