from django.urls import path
from .views import (
    SmartSearchView,
    PricePredictionView,
    RecommendationsView,
    SimilarPackagesView,
    DemandForecastView,
    TrainModelsView,
    GeminiStatusView,
)

urlpatterns = [
    path('search/', SmartSearchView.as_view(), name='ml-smart-search'),
    path('recommendations/', RecommendationsView.as_view(), name='ml-recommendations'),
    path('packages/<int:pk>/predict-price/', PricePredictionView.as_view(), name='ml-predict-price'),
    path('packages/<int:pk>/similar/', SimilarPackagesView.as_view(), name='ml-similar-packages'),
    path('packages/<int:pk>/demand/', DemandForecastView.as_view(), name='ml-demand-forecast'),
    path('train/', TrainModelsView.as_view(), name='ml-train-models'),
    path('gemini-status/', GeminiStatusView.as_view(), name='ml-gemini-status'),
]
