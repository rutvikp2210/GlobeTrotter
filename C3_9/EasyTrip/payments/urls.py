from django.urls import path
from .views import InitiatePaymentView, PaymentHistoryView

urlpatterns = [
    path('initiate/', InitiatePaymentView.as_view(), name='initiate-payment'),
    path('history/', PaymentHistoryView.as_view(), name='payment-history'),
]
