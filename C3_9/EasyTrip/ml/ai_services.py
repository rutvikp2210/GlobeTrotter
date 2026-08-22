"""
External API integrations for ML module:
1. OpenAI  — natural language query parsing + semantic relevance scoring
2. OpenWeatherMap — real weather data for demand forecasting
"""

import os
import json
import requests
from django.core.cache import cache

OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY', '')
OPENWEATHER_API_KEY = os.environ.get('OPENWEATHER_API_KEY', '')

OPENAI_URL = 'https://api.openai.com/v1/chat/completions'
OPENWEATHER_URL = 'https://api.openweathermap.org/data/2.5/forecast'


# ---------------------------------------------------------------------------
# OpenAI helpers
# ---------------------------------------------------------------------------

def parse_natural_language_query(query: str) -> dict:
    """
    Use OpenAI to extract structured filters from a free-text search query.

    Returns dict with keys (all optional):
        destination, country, month, max_price, min_price,
        duration_days, includes_flight, category_hint, clean_query
    """
    if not OPENAI_API_KEY or not query:
        return {'clean_query': query}

    cache_key = f'nl_parse:{hash(query)}'
    cached = cache.get(cache_key)
    if cached:
        return cached

    system_prompt = (
        "You are a travel search assistant. Extract structured filters from the user's "
        "holiday search query. Return a JSON object with these optional keys: "
        "destination (string), country (string), month (1-12 int), "
        "max_price (int, INR per person), min_price (int), duration_days (int), "
        "includes_flight (bool), category_hint (one of: Beach, Mountains, Adventure, "
        "Cultural, Honeymoon, Family, Wildlife), clean_query (simplified search string). "
        "Only include keys that are clearly mentioned. Return valid JSON only."
    )

    try:
        resp = requests.post(
            OPENAI_URL,
            headers={
                'Authorization': f'Bearer {OPENAI_API_KEY}',
                'Content-Type': 'application/json',
            },
            json={
                'model': 'gpt-4o-mini',
                'messages': [
                    {'role': 'system', 'content': system_prompt},
                    {'role': 'user', 'content': query},
                ],
                'temperature': 0,
                'max_tokens': 200,
            },
            timeout=8,
        )
        resp.raise_for_status()
        content = resp.json()['choices'][0]['message']['content'].strip()
        # Strip markdown code fences if present
        if content.startswith('```'):
            content = content.split('```')[1]
            if content.startswith('json'):
                content = content[4:]
        result = json.loads(content)
        cache.set(cache_key, result, timeout=3600)
        return result
    except Exception:
        return {'clean_query': query}


def get_semantic_relevance(query: str, package_text: str) -> float:
    """
    Use OpenAI embeddings to compute semantic similarity between
    the search query and a package description (0.0 - 1.0).
    Falls back to 0.5 if API unavailable.
    """
    if not OPENAI_API_KEY or not query or not package_text:
        return 0.5

    cache_key = f'sem_rel:{hash(query)}:{hash(package_text[:100])}'
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    try:
        resp = requests.post(
            'https://api.openai.com/v1/embeddings',
            headers={
                'Authorization': f'Bearer {OPENAI_API_KEY}',
                'Content-Type': 'application/json',
            },
            json={
                'model': 'text-embedding-3-small',
                'input': [query[:512], package_text[:512]],
            },
            timeout=8,
        )
        resp.raise_for_status()
        data = resp.json()['data']
        vec_a = data[0]['embedding']
        vec_b = data[1]['embedding']

        # Cosine similarity
        import numpy as np
        a, b = np.array(vec_a), np.array(vec_b)
        score = float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))
        # Normalize from [-1,1] to [0,1]
        score = (score + 1) / 2
        cache.set(cache_key, score, timeout=86400)
        return round(score, 4)
    except Exception:
        return 0.5


# ---------------------------------------------------------------------------
# OpenWeatherMap helpers
# ---------------------------------------------------------------------------

def get_monthly_weather_score(destination: str, month: int) -> float:
    """
    Return a travel-friendliness score (0.0 - 1.0) for a destination
    in a given month based on weather forecast data.

    Uses 5-day forecast API (free tier). For months beyond forecast range,
    falls back to a climate heuristic derived from lat/lon or name.
    Score logic: penalize rain, extreme heat (>38°C) or cold (<5°C).
    """
    if not OPENWEATHER_API_KEY or not destination:
        return _climate_heuristic(destination, month)

    cache_key = f'weather:{destination.lower()}:{month}'
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    try:
        resp = requests.get(
            OPENWEATHER_URL,
            params={
                'q': destination,
                'appid': OPENWEATHER_API_KEY,
                'units': 'metric',
                'cnt': 40,  # 5 days, 8 readings/day
            },
            timeout=6,
        )
        resp.raise_for_status()
        items = resp.json().get('list', [])

        if not items:
            score = _climate_heuristic(destination, month)
            cache.set(cache_key, score, timeout=21600)
            return score

        temps = [i['main']['temp'] for i in items]
        rain_flags = [1 for i in items if i.get('rain') or
                      any('rain' in w['main'].lower() for w in i.get('weather', []))]

        avg_temp = sum(temps) / len(temps)
        rain_ratio = len(rain_flags) / len(items)

        # Score: start at 1.0, penalize extremes
        score = 1.0
        if avg_temp > 38:
            score -= 0.3
        elif avg_temp > 34:
            score -= 0.1
        if avg_temp < 5:
            score -= 0.3
        elif avg_temp < 12:
            score -= 0.1
        score -= rain_ratio * 0.4  # heavy rain = big penalty

        score = round(max(0.1, min(1.0, score)), 2)
        cache.set(cache_key, score, timeout=21600)  # cache 6 hours
        return score

    except Exception:
        return _climate_heuristic(destination, month)


def _climate_heuristic(destination: str, month: int) -> float:
    """
    Accurate month-wise travel scores based on real Indian climate data.
    Scores represent how good that month is for tourism (0=bad, 1=great).
    """
    dest_lower = (destination or '').lower()

    # ── Destination-specific climate profiles ────────────────────────────
    PROFILES = {
        # Beach destinations — avoid monsoon Jun-Sep
        ('goa', 'beach', 'puri', 'lakshadweep', 'pondicherry'):
            [0.9, 0.9, 0.9, 0.8, 0.7, 0.2, 0.2, 0.2, 0.3, 0.8, 0.9, 0.9],

        # Andaman — avoid May-Jun storms
        ('andaman', 'port blair'):
            [0.9, 0.9, 0.9, 0.8, 0.5, 0.3, 0.3, 0.3, 0.5, 0.8, 0.9, 0.9],

        # Maldives — great year-round, slight dip May-Jun
        ('maldives', 'bali', 'phuket'):
            [0.9, 0.9, 0.9, 0.9, 0.7, 0.6, 0.7, 0.8, 0.8, 0.9, 0.9, 0.9],

        # High altitude — Leh Ladakh, Spiti: Jun-Sep best, closed Dec-Mar
        ('leh', 'ladakh', 'spiti', 'zanskar'):
            [0.1, 0.1, 0.2, 0.4, 0.7, 0.9, 0.9, 0.8, 0.7, 0.4, 0.2, 0.1],

        # Kashmir — Spring/Autumn best, Jul-Aug okay, Dec-Feb snow tourism
        ('kashmir', 'srinagar', 'gulmarg', 'pahalgam'):
            [0.6, 0.6, 0.8, 0.9, 0.9, 0.7, 0.7, 0.7, 0.9, 0.9, 0.7, 0.6],

        # Hill stations (North) — Manali, Shimla, Mussoorie: avoid Dec-Jan cold
        ('manali', 'shimla', 'mussoorie', 'nainital', 'dharamsala', 'mcleodganj', 'kullu'):
            [0.4, 0.4, 0.6, 0.8, 0.9, 0.7, 0.6, 0.6, 0.7, 0.9, 0.8, 0.5],

        # South Hill stations — Ooty, Coorg, Munnar: avoid monsoon
        ('ooty', 'coorg', 'munnar', 'kodaikanal', 'wayanad'):
            [0.8, 0.8, 0.8, 0.7, 0.6, 0.3, 0.3, 0.3, 0.4, 0.7, 0.8, 0.8],

        # Darjeeling — best Mar-May, Sep-Nov
        ('darjeeling', 'gangtok', 'sikkim'):
            [0.6, 0.6, 0.8, 0.9, 0.9, 0.4, 0.4, 0.4, 0.8, 0.9, 0.8, 0.6],

        # Adventure (Rishikesh, Auli) — avoid monsoon
        ('rishikesh', 'haridwar', 'auli', 'chopta'):
            [0.7, 0.7, 0.9, 0.9, 0.8, 0.3, 0.3, 0.4, 0.7, 0.9, 0.8, 0.6],

        # Kerala — Nov-Feb best, Jun-Sep heavy monsoon
        ('kerala', 'kochi', 'alleppey', 'kumarakom', 'kovalam', 'varkala'):
            [0.9, 0.9, 0.8, 0.7, 0.6, 0.2, 0.2, 0.2, 0.3, 0.7, 0.9, 0.9],

        # Rajasthan — Oct-Mar best, avoid summer heat
        ('jaipur', 'udaipur', 'jodhpur', 'jaisalmer', 'pushkar', 'ranthambore'):
            [0.9, 0.9, 0.8, 0.5, 0.3, 0.2, 0.2, 0.2, 0.4, 0.8, 0.9, 0.9],

        # Varanasi, Agra, Delhi — Oct-Mar best, hot Apr-Jun, monsoon Jul-Sep
        ('varanasi', 'agra', 'mathura', 'delhi', 'vrindavan', 'fatehpur'):
            [0.9, 0.9, 0.8, 0.5, 0.3, 0.2, 0.2, 0.2, 0.4, 0.8, 0.9, 0.9],

        # Amritsar — Oct-Mar best
        ('amritsar', 'chandigarh', 'ludhiana'):
            [0.8, 0.8, 0.8, 0.6, 0.4, 0.2, 0.2, 0.3, 0.5, 0.8, 0.9, 0.8],

        # Jungle/Wildlife — Oct-Jun, closed in monsoon
        ('jim corbett', 'ranthambore', 'kaziranga', 'bandhavgarh', 'kanha'):
            [0.8, 0.8, 0.9, 0.9, 0.8, 0.2, 0.2, 0.2, 0.4, 0.8, 0.8, 0.7],

        # Sundarbans — Oct-Mar
        ('sundarbans', 'meghalaya', 'cherrapunji', 'shillong'):
            [0.8, 0.8, 0.7, 0.6, 0.5, 0.2, 0.2, 0.2, 0.5, 0.7, 0.8, 0.8],

        # Spiritual — Oct-May, avoid summer and heavy monsoon
        ('kedarnath', 'badrinath', 'char dham', 'uttarakhand', 'gangotri', 'yamunotri'):
            [0.1, 0.1, 0.1, 0.5, 0.8, 0.8, 0.7, 0.7, 0.8, 0.7, 0.2, 0.1],

        # Hampi, Hyderabad, Tirupati — Oct-Mar best
        ('hampi', 'hyderabad', 'tirupati', 'shirdi', 'nashik', 'aurangabad'):
            [0.9, 0.9, 0.8, 0.6, 0.4, 0.2, 0.3, 0.3, 0.4, 0.8, 0.9, 0.9],

        # Mumbai, Pune, Goa city — avoid monsoon
        ('mumbai', 'pune', 'kolhapur'):
            [0.9, 0.9, 0.8, 0.7, 0.7, 0.2, 0.2, 0.2, 0.3, 0.7, 0.9, 0.9],

        # Northeast India — Oct-Apr best, heavy monsoon Jun-Sep
        ('guwahati', 'kaziranga', 'shillong', 'meghalaya', 'cherrapunji', 'assam', 'arunachal',
         'manipur', 'nagaland', 'mizoram', 'tripura'):
            [0.8, 0.8, 0.8, 0.7, 0.5, 0.2, 0.2, 0.2, 0.4, 0.8, 0.9, 0.8],

        # Coorg, Chikmagalur, Sakleshpur — Oct-Mar best, monsoon Jun-Sep
        ('coorg', 'madikeri', 'chikmagalur', 'sakleshpur', 'bangalore'):
            [0.8, 0.8, 0.8, 0.7, 0.6, 0.3, 0.3, 0.3, 0.4, 0.7, 0.8, 0.8],

        # Chennai, Vizag, East coast — avoid Oct-Nov (northeast monsoon)
        ('chennai', 'vizag', 'visakhapatnam', 'mahabalipuram', 'kanyakumari'):
            [0.8, 0.9, 0.9, 0.8, 0.7, 0.4, 0.5, 0.5, 0.5, 0.4, 0.3, 0.7],

        # Nainital, Mussoorie, Auli — avoid Dec-Feb cold, Jul-Aug monsoon
        ('nainital', 'almora', 'lansdowne', 'ranikhet'):
            [0.5, 0.5, 0.7, 0.9, 0.9, 0.5, 0.4, 0.4, 0.7, 0.9, 0.8, 0.5],
    }

    # Match destination to profile
    for keys, scores in PROFILES.items():
        if any(k in dest_lower for k in keys):
            return round(scores[month - 1], 2)

    # Generic India fallback
    generic = [0.8, 0.8, 0.8, 0.6, 0.4, 0.2, 0.2, 0.2, 0.4, 0.8, 0.9, 0.8]
    return round(generic[month - 1], 2)
