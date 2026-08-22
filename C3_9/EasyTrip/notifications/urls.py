from django.urls import path
from .views import (
    NotificationListView, MarkNotificationReadView,
    UnreadCountView, PriceAlertListCreateView, PriceAlertDeleteView,
)

urlpatterns = [
    path('',                        NotificationListView.as_view(),      name='notifications'),
    path('read/',                   MarkNotificationReadView.as_view(),  name='mark-all-read'),
    path('<int:pk>/read/',          MarkNotificationReadView.as_view(),  name='mark-read'),
    path('unread-count/',           UnreadCountView.as_view(),           name='unread-count'),
    path('price-alerts/',           PriceAlertListCreateView.as_view(),  name='price-alerts'),
    path('price-alerts/<int:pk>/',  PriceAlertDeleteView.as_view(),      name='delete-price-alert'),
]
