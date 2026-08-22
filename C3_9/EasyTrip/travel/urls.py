from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', include('core.urls')),   # HTML pages
    path('admin/', admin.site.urls),
    path('api/auth/', include('accounts.urls')),
    path('api/admin/', include('accounts.admin_urls')),
    path('api/flights/', include('flights.urls')),
    path('api/hotels/', include('hotels.urls')),
    path('api/trains/', include('trains.urls')),
    path('api/buses/', include('buses.urls')),
    path('api/holidays/', include('holidays.urls')),
    path('api/bookings/', include('bookings.urls')),
    path('api/payments/', include('payments.urls')),
    path('api/reviews/', include('reviews.urls')),
    path('api/notifications/', include('notifications.urls')),
    path('api/ml/', include('ml.urls')),
    path('api/itinerary/', include('itinerary.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
