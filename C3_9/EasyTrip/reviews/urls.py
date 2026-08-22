from django.urls import path
from .views import ReviewListView, CreateReviewView, ReviewDetailView, MarkReviewHelpfulView

urlpatterns = [
    path('', ReviewListView.as_view(), name='review-list'),
    path('create/', CreateReviewView.as_view(), name='create-review'),
    path('<int:pk>/', ReviewDetailView.as_view(), name='review-detail'),
    path('<int:review_id>/helpful/', MarkReviewHelpfulView.as_view(), name='review-helpful'),
]
