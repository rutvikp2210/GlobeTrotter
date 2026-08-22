from django.urls import path
from .admin_views import (
    AdminLoginView,
    AdminDashboardView, AdminUserListView, AdminUserDetailView,
    AdminBookingListView, AdminBookingDetailView,
    AdminPaymentListView, AdminPromoListView, AdminPromoDetailView,
    AdminPackageListView, AdminPackageDetailView, AdminAnalyticsView,
)

urlpatterns = [
    path('login/',                AdminLoginView.as_view(),              name='admin-login'),
    path('dashboard/',            AdminDashboardView.as_view(),          name='admin-dashboard'),
    path('analytics/',            AdminAnalyticsView.as_view(),          name='admin-analytics'),
    path('users/',                AdminUserListView.as_view(),            name='admin-users'),
    path('users/<int:pk>/',       AdminUserDetailView.as_view(),          name='admin-user-detail'),
    path('bookings/',             AdminBookingListView.as_view(),         name='admin-bookings'),
    path('bookings/<str:booking_id>/', AdminBookingDetailView.as_view(),  name='admin-booking-detail'),
    path('payments/',             AdminPaymentListView.as_view(),         name='admin-payments'),
    path('promos/',               AdminPromoListView.as_view(),           name='admin-promos'),
    path('promos/<int:pk>/',      AdminPromoDetailView.as_view(),         name='admin-promo-detail'),
    path('packages/',             AdminPackageListView.as_view(),         name='admin-packages'),
    path('packages/<int:pk>/',    AdminPackageDetailView.as_view(),       name='admin-package-detail'),
]
