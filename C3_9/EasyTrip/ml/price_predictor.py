"""
AI Price Prediction using Google Gemini API.
Falls back to Random Forest if Gemini unavailable.
"""

import os
import json
import requests
import numpy as np
import joblib
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split

MODEL_PATH   = os.path.join(os.path.dirname(__file__), 'saved_models', 'price_model.pkl')
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', '')

# Gemini new AQ. format uses this endpoint
GEMINI_URL = 'https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent'

MONTH_NAMES = ['January','February','March','April','May','June',
               'July','August','September','October','November','December']


def _gemini_predict(package, month: int):
    """
    Use Gemini to predict price and give reasoning.
    Returns (predicted_price, reasoning) or None on failure.
    """
    if not GEMINI_API_KEY:
        return None, None

    month_name = MONTH_NAMES[month - 1]
    inclusions = []
    if package.includes_flight:    inclusions.append('flights')
    if package.includes_hotel:     inclusions.append('hotel')
    if package.includes_meals:     inclusions.append('meals')
    if package.includes_transfers: inclusions.append('transfers')

    prompt = f"""You are a travel pricing expert for India.

Analyze this holiday package and predict the fair market price for travel in {month_name}:

Package: {package.title}
Destination: {package.destination}
Duration: {package.duration_days} days / {package.duration_nights} nights
Current price: Rs.{package.price_per_person} per person
Category: {package.category.name if package.category else 'General'}
Inclusions: {', '.join(inclusions) if inclusions else 'none'}
Average rating: {package.avg_rating}/5 ({package.total_reviews} reviews)

Consider seasonal demand for {month_name} in India (monsoon Jun-Sep, peak Oct-Feb, summer Apr-May).

Respond ONLY with valid JSON no markdown:
{{"predicted_price": <number>, "price_trend": "higher or lower or same", "demand_level": "High or Medium or Low", "reasoning": "<one sentence>", "best_month": "<best month name>"}}"""

    # Try models in order — newer models have fresh quota
    models = [
        'gemini-3.1-flash-lite',
        'gemini-3.5-flash-lite',
        'gemini-3.5-flash',
        'gemini-2.0-flash-lite',
        'gemini-2.0-flash',
    ]

    for model in models:
        url = f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent'
        try:
            resp = requests.post(
                url,
                headers={'Content-Type': 'application/json'},
                params={'key': GEMINI_API_KEY},
                json={
                    'contents': [{'parts': [{'text': prompt}]}],
                    'generationConfig': {'temperature': 0.3, 'maxOutputTokens': 300},
                },
                timeout=10,
            )
            if resp.status_code == 429:
                continue   # quota exceeded, try next model
            resp.raise_for_status()
            text = resp.json()['candidates'][0]['content']['parts'][0]['text'].strip()
            if '```' in text:
                text = text.split('```')[1]
                if text.startswith('json'):
                    text = text[4:]
            result = json.loads(text)
            return float(result.get('predicted_price', package.price_per_person)), result
        except Exception as e:
            print(f'Gemini model {model} failed: {e}')
            continue

    return None, None


def _get_features(package, month=None):
    return [
        package.duration_days, package.duration_nights,
        float(package.avg_rating), package.total_reviews,
        int(package.includes_flight), int(package.includes_hotel),
        int(package.includes_meals), int(package.includes_transfers),
        package.min_persons, month or 6,
    ]


def train_price_model():
    from holidays.models import HolidayPackage
    packages = HolidayPackage.objects.filter(is_active=True)
    if packages.count() < 5:
        return None, 'Not enough data (need 5+ packages)'
    X, y = [], []
    for pkg in packages:
        for month in range(1, 13):
            seasonal = 1.0 + 0.15 * np.sin((month - 3) * np.pi / 6)
            X.append(_get_features(pkg, month))
            y.append(float(pkg.price_per_person) * seasonal)
    X, y = np.array(X), np.array(y)
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
    model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
    model.fit(X_tr, y_tr)
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    return model, f'Price model trained. R²={model.score(X_te, y_te):.3f}'


def predict_price(package, month=None):
    """Returns (predicted_price, gemini_details_or_None)"""
    from django.utils import timezone
    if month is None:
        month = timezone.now().month

    # Try Gemini first
    price, details = _gemini_predict(package, month)
    if price is not None:
        return round(price, 2), details

    # Fallback: Random Forest
    if not os.path.exists(MODEL_PATH):
        model, _ = train_price_model()
        if model is None:
            return float(package.price_per_person), None
    else:
        model = joblib.load(MODEL_PATH)

    features = np.array([_get_features(package, month)])
    return round(float(model.predict(features)[0]), 2), None
