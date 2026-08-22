"""
Demand Forecasting using booking history + real weather data.
Predicts demand score (0-1) for a package in a given month.
Blends ML model with OpenWeatherMap weather score.
"""

import numpy as np
import joblib
import os
from sklearn.ensemble import GradientBoostingRegressor
from .ai_services import get_monthly_weather_score

MODEL_PATH = os.path.join(os.path.dirname(__file__), 'saved_models', 'demand_model.pkl')

# Seasonal demand weights per month (index 0 = Jan)
DEFAULT_SEASONAL_WEIGHTS = [
    0.85, 0.80, 0.75, 0.65, 0.60, 0.40,  # Jan-Jun
    0.35, 0.40, 0.55, 0.80, 0.90, 0.95   # Jul-Dec
]


def train_demand_model():
    """Train demand model from HolidayBooking history (includes weather as feature)."""
    from bookings.models import HolidayBooking
    from holidays.models import HolidayPackage

    bookings = HolidayBooking.objects.select_related(
        'booking', 'package', 'departure'
    ).filter(booking__status__in=['CONFIRMED', 'COMPLETED'])

    if bookings.count() < 10:
        return None, "Not enough bookings to train demand model"

    demand_map = {}
    for b in bookings:
        if b.departure:
            key = (b.package_id, b.departure.departure_date.month)
            demand_map[key] = demand_map.get(key, 0) + 1

    packages = {p.id: p for p in HolidayPackage.objects.filter(is_active=True)}
    X, y = [], []

    max_demand = max(demand_map.values()) if demand_map else 1
    for (pkg_id, month), count in demand_map.items():
        pkg = packages.get(pkg_id)
        if not pkg:
            continue
        weather_score = get_monthly_weather_score(pkg.destination, month)
        X.append([
            pkg.duration_days,
            float(pkg.price_per_person),
            float(pkg.avg_rating),
            pkg.total_reviews,
            int(pkg.includes_flight),
            month,
            weather_score,
        ])
        y.append(count / max_demand)

    if len(X) < 5:
        return None, "Not enough varied data for demand model"

    model = GradientBoostingRegressor(n_estimators=100, random_state=42)
    model.fit(np.array(X), np.array(y))

    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    return model, "Demand model trained successfully"


def predict_demand(package, month=None):
    """
    Returns demand score (0.0–1.0) blending ML prediction + real weather score.
    Falls back to seasonal heuristic if model not trained.
    """
    if month is None:
        from django.utils import timezone
        month = timezone.now().month

    weather_score = get_monthly_weather_score(package.destination, month)

    if os.path.exists(MODEL_PATH):
        try:
            model = joblib.load(MODEL_PATH)
            features = np.array([[
                package.duration_days,
                float(package.price_per_person),
                float(package.avg_rating),
                package.total_reviews,
                int(package.includes_flight),
                month,
                weather_score,
            ]])
            ml_score = float(model.predict(features)[0])
            ml_score = max(0.0, min(1.0, ml_score))
            score = 0.6 * ml_score + 0.4 * weather_score
            return round(score, 2)
        except Exception:
            pass

    # Fallback: blend seasonal heuristic with weather
    seasonal = DEFAULT_SEASONAL_WEIGHTS[month - 1]
    return round(0.6 * seasonal + 0.4 * weather_score, 2)


def get_demand_label(score):
    if score >= 0.8:
        return 'High'
    elif score >= 0.5:
        return 'Medium'
    else:
        return 'Low'
