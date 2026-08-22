from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.utils import timezone

from holidays.models import HolidayPackage, HolidayCategory
from holidays.serializers import HolidayPackageListSerializer
from .price_predictor import predict_price, train_price_model
from .recommender import get_similar_packages, get_recommendations_for_user
from .demand_forecaster import predict_demand, get_demand_label, train_demand_model
from .smart_search import smart_search, parse_query_filters


class SmartSearchView(APIView):
    """
    Gemini-powered natural language holiday search.
    GET /api/ml/search/?q=beach trip under 10000
    GET /api/ml/search/?q=honeymoon package 15k to 25k with flights
    """
    permission_classes = [AllowAny]

    def get(self, request):
        query       = request.query_params.get('q', '').strip()
        month       = request.query_params.get('month')
        destination = request.query_params.get('destination', '')
        min_price   = request.query_params.get('min_price')
        max_price   = request.query_params.get('max_price')
        category    = request.query_params.get('category')

        # Parse NL query with Gemini (or regex fallback)
        parsed = {}
        if query:
            parsed = parse_query_filters(query)

        try:
            month = int(month) if month else parsed.get('month') or timezone.now().month
        except (ValueError, TypeError):
            month = timezone.now().month

        qs = HolidayPackage.objects.filter(is_active=True).select_related('category')

        # Apply filters (explicit params > Gemini parsed)
        eff_dest    = destination or parsed.get('destination', '')
        eff_min     = min_price   or parsed.get('min_price')
        eff_max     = max_price   or parsed.get('max_price')
        eff_cat     = category    or parsed.get('category')
        eff_flight  = parsed.get('includes_flight')
        eff_days    = parsed.get('duration_days')

        if eff_dest:    qs = qs.filter(destination__icontains=eff_dest)
        if eff_min:     qs = qs.filter(price_per_person__gte=float(eff_min))
        if eff_max:     qs = qs.filter(price_per_person__lte=float(eff_max))
        if eff_cat:     qs = qs.filter(category__name__iexact=eff_cat)
        if eff_flight:  qs = qs.filter(includes_flight=True)
        if eff_days:    qs = qs.filter(duration_days=eff_days)

        # If strict filters return nothing, relax category/destination and try again
        if not qs.exists() and (eff_cat or eff_dest):
            qs_relaxed = HolidayPackage.objects.filter(is_active=True).select_related('category')
            if eff_min:     qs_relaxed = qs_relaxed.filter(price_per_person__gte=float(eff_min))
            if eff_max:     qs_relaxed = qs_relaxed.filter(price_per_person__lte=float(eff_max))
            if eff_flight:  qs_relaxed = qs_relaxed.filter(includes_flight=True)
            qs = qs_relaxed
            parsed['_relaxed'] = True

        user_id = request.user.id if request.user.is_authenticated else None
        results = smart_search(qs, query=query, user_id=user_id, month=month)

        data = []
        for pkg, scores in results:
            serialized = HolidayPackageListSerializer(pkg, context={'request': request}).data
            serialized['demand_label']    = get_demand_label(scores['demand_score'])
            serialized['demand_score']    = scores['demand_score']
            serialized['is_personalized'] = scores['is_personalized']
            data.append(serialized)

        response_parsed = {k: v for k, v in parsed.items() if k not in ('_gemini', '_relaxed')}

        return Response({
            'count':        len(data),
            'parsed_query': response_parsed,
            'ai_powered':   parsed.get('_gemini', False),
            'relaxed':      parsed.get('_relaxed', False),
            'summary':      parsed.get('summary', ''),
            'results':      data,
        })


class PricePredictionView(APIView):
    """Predict price for a holiday package given travel month."""
    permission_classes = [AllowAny]

    def get(self, request, pk):
        try:
            package = HolidayPackage.objects.get(pk=pk, is_active=True)
        except HolidayPackage.DoesNotExist:
            return Response({'error': 'Package not found'}, status=404)

        month = request.query_params.get('month')
        try:
            month = int(month) if month else timezone.now().month
        except (ValueError, TypeError):
            month = timezone.now().month

        predicted_price, gemini_details = predict_price(package, month)
        actual_price  = float(package.price_per_person)
        demand_score  = predict_demand(package, month)

        # Demand should correlate with price trend:
        # If predicted price > current (price going up), demand is higher
        price_diff_pct = (predicted_price - actual_price) / actual_price * 100 if actual_price else 0
        if price_diff_pct >= 10:
            # Price increasing significantly → High demand
            demand_score = max(demand_score, 0.75)
        elif price_diff_pct >= 3:
            # Price slightly higher → Medium demand
            demand_score = max(demand_score, 0.5)
        elif price_diff_pct < -5:
            # Price dropping → Low demand
            demand_score = min(demand_score, 0.4)

        resp = {
            'package_id':      pk,
            'actual_price':    actual_price,
            'predicted_price': predicted_price,
            'travel_month':    month,
            'demand_score':    demand_score,
            'demand_label':    get_demand_label(demand_score),
            'price_trend':     'higher' if predicted_price > actual_price else 'lower',
            'ai_powered':      gemini_details is not None,
        }

        if gemini_details:
            resp['reasoning']   = gemini_details.get('reasoning', '')
            resp['best_month']  = gemini_details.get('best_month', '')
            resp['demand_level']= gemini_details.get('demand_level', '')

        return Response(resp)


class RecommendationsView(APIView):
    """Get personalized holiday package recommendations."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        top_n = int(request.query_params.get('n', 6))
        packages = get_recommendations_for_user(request.user.id, top_n=top_n)
        serializer = HolidayPackageListSerializer(packages, many=True, context={'request': request})
        return Response({'results': serializer.data})


class SimilarPackagesView(APIView):
    """Get packages similar to a given package (content-based)."""
    permission_classes = [AllowAny]

    def get(self, request, pk):
        try:
            HolidayPackage.objects.get(pk=pk, is_active=True)
        except HolidayPackage.DoesNotExist:
            return Response({'error': 'Package not found'}, status=404)

        top_n = int(request.query_params.get('n', 6))
        packages = get_similar_packages(pk, top_n=top_n)
        serializer = HolidayPackageListSerializer(packages, many=True, context={'request': request})
        return Response({'results': serializer.data})


class DemandForecastView(APIView):
    """Get demand forecast for a package across all months."""
    permission_classes = [AllowAny]

    def get(self, request, pk):
        try:
            package = HolidayPackage.objects.get(pk=pk, is_active=True)
        except HolidayPackage.DoesNotExist:
            return Response({'error': 'Package not found'}, status=404)

        forecast = []
        month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                       'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        for m in range(1, 13):
            score = predict_demand(package, m)
            forecast.append({
                'month': m,
                'month_name': month_names[m - 1],
                'demand_score': score,
                'demand_label': get_demand_label(score),
            })

        return Response({'package_id': pk, 'forecast': forecast})


class TrainModelsView(APIView):
    """Admin endpoint to retrain ML models."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        if not request.user.is_staff:
            return Response({'error': 'Admin only'}, status=403)

        _, price_msg = train_price_model()
        _, demand_msg = train_demand_model()

        return Response({
            'price_model': price_msg,
            'demand_model': demand_msg,
        })


class GeminiStatusView(APIView):
    """Check Gemini API key status and test connectivity."""
    permission_classes = [AllowAny]

    def get(self, request):
        from .smart_search import GEMINI_API_KEY, _KEY_VALID, GEMINI_MODELS
        import requests as req

        status = {
            'key_present': bool(GEMINI_API_KEY),
            'key_valid_format': _KEY_VALID,
            'connected': False,
            'active_model': None,
            'message': '',
        }

        if not GEMINI_API_KEY:
            status['message'] = 'No GEMINI_API_KEY set in .env. Get a free key from https://aistudio.google.com'
            return Response(status)

        if not _KEY_VALID:
            status['message'] = (
                'Key format is invalid (must start with "AIza"). '
                'Your current key appears to be a Vertex AI / service-account token. '
                'Get a free Google AI Studio key from https://aistudio.google.com'
            )
            return Response(status)

        # Try a quick ping
        for model in GEMINI_MODELS:
            try:
                r = req.post(
                    f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent',
                    headers={'Content-Type': 'application/json'},
                    params={'key': GEMINI_API_KEY},
                    json={'contents': [{'parts': [{'text': 'Say OK'}]}],
                          'generationConfig': {'maxOutputTokens': 5}},
                    timeout=6,
                )
                if r.status_code == 200:
                    status['connected'] = True
                    status['active_model'] = model
                    status['message'] = f'Gemini is working! Using {model}.'
                    return Response(status)
                elif r.status_code == 403:
                    status['message'] = 'Key is valid format but access denied (403). Make sure the Generative Language API is enabled in Google Cloud Console.'
                    return Response(status)
                elif r.status_code == 429:
                    status['message'] = f'Rate limited on {model}, trying next...'
                    continue
            except Exception as e:
                status['message'] = f'Connection error: {e}'
                continue

        if not status['connected']:
            status['message'] = 'Key format looks valid but all models failed. Check your quota or enable the API at console.cloud.google.com.'

        return Response(status)
