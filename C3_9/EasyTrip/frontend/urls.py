from django.urls import path
from . import views

app_name = 'frontend'

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path('bookings/<int:pk>/', views.booking_detail, name='booking_detail'),
    path('bookings/<int:pk>/pay/', views.payment_page, name='payment_page'),
    path('bookings/<int:pk>/cancel/', views.cancel_booking, name='cancel_booking'),

    # JSON endpoints backing the payment page's JS
    path('api-internal/create-order/', views.api_create_order, name='api_create_order'),
    path('api-internal/verify-payment/', views.api_verify_payment, name='api_verify_payment'),
    path('api-internal/wallet-pay/', views.api_wallet_pay, name='api_wallet_pay'),
]
