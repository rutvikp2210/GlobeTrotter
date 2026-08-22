"""
Smart Search using Gemini for NL query parsing + ML ranking.
"""
import re
import json
import requests
import os
import logging
import numpy as np
from django.utils import timezone
from .demand_forecaster import predict_demand
from .recommender import get_recommendations_for_user

logger = logging.getLogger(__name__)

GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', '')

# Validate key format — Google AI Studio keys start with "AIza"
# Vertex AI / service-account tokens (AQ., ya29.) are NOT valid here
_KEY_VALID = bool(GEMINI_API_KEY and GEMINI_API_KEY.startswith('AIza') and len(GEMINI_API_KEY) > 20)

if GEMINI_API_KEY and not _KEY_VALID:
    logger.warning(
        "GEMINI_API_KEY is set but appears invalid (should start with 'AIza'). "
        "Get a free key from https://aistudio.google.com → 'Get API Key'. "
        "Smart search will use regex fallback until a valid key is provided."
    )

# Valid Gemini model names (in order of preference / cost)
GEMINI_MODELS = [
    'gemini-2.0-flash-lite',
    'gemini-1.5-flash-8b',
    'gemini-1.5-flash',
]


def _gemini_parse_query(query: str) -> dict:
    """Use Gemini to parse natural language search into structured filters."""
    if not _KEY_VALID or not query:
        return _regex_parse(query)

    prompt = (
        'Parse this travel search query into structured filters.\n'
        f'Query: "{query}"\n\n'
        'Return ONLY valid JSON with these optional fields:\n'
        '{"max_price": <number or null>, "min_price": <number or null>, '
        '"destination": "<city or null>", '
        '"category": "<Beach|Mountains|Temple|Hills|Adventure|Honeymoon|Wildlife or null>", '
        '"duration_days": <number or null>, "includes_flight": <true|false|null>, '
        '"month": <1-12 or null>, "summary": "<one line summary>"}\n\n'
        'Examples:\n'
        '"beach trip under 10000" -> {"max_price":10000,"category":"Beach"}\n'
        '"manali 5 days with flight" -> {"destination":"Manali","duration_days":5,"includes_flight":true}\n'
        '"honeymoon 15000 to 25000" -> {"category":"Honeymoon","min_price":15000,"max_price":25000}\n'
        '"adventure under 8k" -> {"category":"Adventure","max_price":8000}'
    )

    for model in GEMINI_MODELS:
        try:
            r = requests.post(
                f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent',
                headers={'Content-Type': 'application/json'},
                params={'key': GEMINI_API_KEY},
                json={
                    'contents': [{'parts': [{'text': prompt}]}],
                    'generationConfig': {'temperature': 0, 'maxOutputTokens': 200},
                },
                timeout=8,
            )
            if r.status_code == 429:
                continue
            if r.status_code == 400:
                # Bad request — key might be for wrong project/API
                logger.warning("Gemini API returned 400 — check your API key and ensure Generative Language API is enabled.")
                break
            r.raise_for_status()
            text = r.json()['candidates'][0]['content']['parts'][0]['text'].strip()
            if '```' in text:
                text = text.split('```')[1]
                if text.startswith('json'):
                    text = text[4:]
            result = json.loads(text)
            result['_gemini'] = True
            logger.info("Gemini parsed query successfully using model %s", model)
            return result
        except Exception as e:
            logger.debug("Gemini model %s failed: %s", model, e)
            continue

    # All models failed — fall back to regex
    return _regex_parse(query)


def _regex_parse(query: str) -> dict:
    """Fallback regex parser for price/category when Gemini unavailable."""
    result = {}
    q = (query or '').lower()

    # Price: "under 25k", "below 10000", "upto 15k", "within 20000", "max 5000"
    under = re.search(
        r'(?:under|below|upto|up to|max|within|less than|<)\s*(?:rs\.?|inr|rupees?)?\s*(\d+)\s*(k|thousand)?',
        q
    )
    if under:
        val = int(under.group(1))
        unit = under.group(2) or ''
        result['max_price'] = val * 1000 if (unit in ('k', 'thousand') or val < 1000) else val

    # Price range: "15k to 25k", "10000-20000"
    range_m = re.search(r'(\d+)\s*(k?)\s*(?:to|-)\s*(\d+)\s*(k?)', q)
    if range_m and not under:
        lo, lo_k = int(range_m.group(1)), range_m.group(2)
        hi, hi_k = int(range_m.group(3)), range_m.group(4)
        result['min_price'] = lo * 1000 if (lo_k == 'k' or lo < 1000) else lo
        result['max_price'] = hi * 1000 if (hi_k == 'k' or hi < 1000) else hi

    # Category keywords
    cats = {
        'beach': 'Beach', 'sea': 'Beach', 'coastal': 'Beach',
        'mountain': 'Mountains', 'mountains': 'Mountains', 'himalaya': 'Mountains', 'snow': 'Mountains',
        'hill': 'Hills', 'hills': 'Hills',
        'adventure': 'Adventure', 'trek': 'Adventure', 'trekking': 'Adventure', 'camping': 'Adventure',
        'temple': 'Temple', 'spiritual': 'Temple', 'pilgrimage': 'Temple', 'religious': 'Temple',
        'honeymoon': 'Honeymoon', 'romantic': 'Honeymoon', 'couple': 'Honeymoon',
        'wildlife': 'Wildlife', 'safari': 'Wildlife', 'jungle': 'Wildlife',
    }
    for kw, cat in cats.items():
        if kw in q:
            result['category'] = cat
            break

    # Flight included
    if re.search(r'with\s*flight|flight\s*included|flights?\s*included|include\s*flight', q):
        result['includes_flight'] = True

    # Duration: "5 days", "7 night"
    dur = re.search(r'(\d+)\s*(?:day|days|night|nights)', q)
    if dur:
        result['duration_days'] = int(dur.group(1))

    # Destination hints (common cities)
    destinations = [
        'goa', 'manali', 'kashmir', 'kerala', 'shimla', 'darjeeling',
        'rishikesh', 'varanasi', 'rajasthan', 'jaipur', 'udaipur',
        'andaman', 'leh', 'ladakh', 'ooty', 'coorg', 'mussoorie',
        'amritsar', 'agra', 'hyderabad', 'bangalore', 'mumbai', 'delhi',
    ]
    for dest in destinations:
        if dest in q:
            result['destination'] = dest.capitalize()
            break

    return result


def parse_query_filters(query: str) -> dict:
    return _gemini_parse_query(query)


def _price_competitiveness(package, all_prices):
    if not all_prices or max(all_prices) == min(all_prices):
        return 0.5
    price = float(package.price_per_person)
    return 1 - (price - min(all_prices)) / (max(all_prices) - min(all_prices))


def _text_score(package, query):
    if not query:
        return 0.5
    words = query.lower().split()
    text = f"{package.title} {package.destination} {package.description}".lower()
    matches = sum(1 for w in words if w in text)
    return matches / len(words) if words else 0.5


def smart_search(queryset, query=None, user_id=None, month=None, **kwargs):
    packages = list(queryset)
    if not packages:
        return []

    parsed = {}
    if query:
        parsed = _gemini_parse_query(query)

    if month is None:
        month = parsed.get('month') or timezone.now().month

    all_prices = [float(p.price_per_person) for p in packages]

    rec_ids = set()
    if user_id:
        try:
            recs = get_recommendations_for_user(user_id, top_n=20)
            rec_ids = {p.id for p in recs}
        except Exception:
            pass

    scored = []
    for pkg in packages:
        text_s     = _text_score(pkg, query)
        price_s    = _price_competitiveness(pkg, all_prices)
        demand_s   = predict_demand(pkg, month)
        rating_s   = float(pkg.avg_rating) / 5.0
        review_s   = min(pkg.total_reviews / 100.0, 1.0)
        featured_s = 1.0 if pkg.is_featured else 0.0
        personal_s = 1.0 if pkg.id in rec_ids else 0.0

        composite = (
            text_s     * 0.25 +
            demand_s   * 0.20 +
            rating_s   * 0.20 +
            price_s    * 0.15 +
            review_s   * 0.05 +
            featured_s * 0.05 +
            personal_s * 0.10
        )

        scored.append((pkg, {
            'composite_score': round(composite, 4),
            'demand_score':    demand_s,
            'text_relevance':  round(text_s, 4),
            'is_personalized': pkg.id in rec_ids,
            'parsed_filters':  parsed,
        }))

    scored.sort(key=lambda x: x[1]['composite_score'], reverse=True)
    return scored
