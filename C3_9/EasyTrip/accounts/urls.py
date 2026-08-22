from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (RegisterView, LoginView, LogoutView, ProfileView,
                    TravelerProfileViewSet, SavedCardViewSet, WishListViewSet, WalletView,
                    GoogleLoginView)


router = DefaultRouter()
router.register('travelers', TravelerProfileViewSet, basename='traveler')
router.register('saved-cards', SavedCardViewSet, basename='saved-card')
router.register('wishlist', WishListViewSet, basename='wishlist')

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('profile/', ProfileView.as_view(), name='profile'),
    path('wallet/', WalletView.as_view(), name='wallet'),
    path('google/', GoogleLoginView.as_view(), name='google-login'),
    path('', include(router.urls)),
]
