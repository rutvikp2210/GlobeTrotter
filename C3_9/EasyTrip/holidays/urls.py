from django.urls import path
from .views import (HolidayPackageListView, HolidayPackageDetailView,
                    HolidayCategoryListView, FeaturedPackagesView)

urlpatterns = [
    path('packages/', HolidayPackageListView.as_view(), name='holiday-packages'),
    path('packages/<int:pk>/', HolidayPackageDetailView.as_view(), name='holiday-package-detail'),
    path('categories/', HolidayCategoryListView.as_view(), name='holiday-categories'),
    path('featured/', FeaturedPackagesView.as_view(), name='featured-packages'),
]
