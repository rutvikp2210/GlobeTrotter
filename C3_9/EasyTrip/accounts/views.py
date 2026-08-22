from rest_framework import generics, status, viewsets
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.conf import settings
from decimal import Decimal
import requests as http_requests
from .models import User, TravelerProfile, SavedCard, WishList, LoginOTP
from .serializers import (RegisterSerializer, LoginSerializer, UserSerializer,
                           TravelerProfileSerializer, SavedCardSerializer, WishListSerializer)


EMAIL_SERVICE_URL = 'http://localhost:3001'


def send_otp_via_nodemailer(email, otp, username):
    """Call Node.js email microservice to send OTP."""
    try:
        resp = http_requests.post(
            f'{EMAIL_SERVICE_URL}/send-otp',
            json={'email': email, 'otp': otp, 'username': username},
            timeout=8,
        )
        resp.raise_for_status()
        data = resp.json()
        preview = data.get('preview_url')
        return True, None, preview
    except Exception as e:
        return False, str(e), None


@method_decorator(csrf_exempt, name='dispatch')
class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]
    authentication_classes = []  # No session auth for register

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        token, _ = Token.objects.get_or_create(user=user)
        return Response({'token': token.key, 'user': UserSerializer(user).data}, status=status.HTTP_201_CREATED)


@method_decorator(csrf_exempt, name='dispatch')
class LoginView(APIView):
    """
    Step 1: POST {username, password}        → sends OTP via nodemailer
    Step 2: POST {username, password, otp}   → verifies OTP, returns token
    """
    permission_classes = [AllowAny]
    authentication_classes = []  # No session auth for login

    def post(self, request):
        # Extract fields before serializer validation
        username = request.data.get('username', '')
        password = request.data.get('password', '')
        otp_code = str(request.data.get('otp', '')).strip()

        # Validate credentials first
        serializer = LoginSerializer(data={'username': username, 'password': password}, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']

        # ── Step 2: verify OTP ────────────────────────────────────────────
        if otp_code:
            record = LoginOTP.objects.filter(user=user).order_by('-created_at').first()
            if not record:
                return Response({'error': 'No OTP found. Please login again to get a new OTP.'}, status=400)
            if record.is_used:
                return Response({'error': 'OTP already used. Please login again to get a new OTP.'}, status=400)
            if not record.is_valid():
                return Response({'error': 'OTP has expired. Please login again to get a new OTP.'}, status=400)
            if record.otp.strip() != otp_code:
                return Response({'error': 'Incorrect OTP. Please try again.'}, status=400)
            record.is_used = True
            record.save()
            token, _ = Token.objects.get_or_create(user=user)
            return Response({'token': token.key, 'user': UserSerializer(user).data})

        # ── Step 1: generate & send OTP ───────────────────────────────────
        if not user.email:
            return Response({'error': 'No email on this account. Contact support.'}, status=400)

        otp_obj = LoginOTP.generate_for(user)
        ok, err, preview = send_otp_via_nodemailer(user.email, otp_obj.otp, user.first_name or user.username)
        if not ok:
            # Still return the OTP step so user knows credentials are valid
            # But log the error — don't block login if email service is down
            import logging
            logging.getLogger(__name__).error(f'OTP email send failed for {user.email}: {err}')
            return Response({'error': f'Could not send OTP email: {err}. Make sure the email service is running.'}, status=500)

        masked = f"{user.email[:3]}***@{user.email.split('@')[-1]}"
        resp = {
            'otp_required': True,
            'email': masked,
            'message': 'OTP sent to your registered email.',
        }
        if preview:
            resp['preview_url'] = preview
        return Response(resp)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        request.user.auth_token.delete()
        return Response({'message': 'Logged out successfully.'})


class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


class TravelerProfileViewSet(viewsets.ModelViewSet):
    serializer_class = TravelerProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return TravelerProfile.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class SavedCardViewSet(viewsets.ModelViewSet):
    serializer_class = SavedCardSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return SavedCard.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class WishListViewSet(viewsets.ModelViewSet):
    serializer_class = WishListSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return WishList.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class WalletView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({'balance': request.user.mmt_wallet_balance})

    def post(self, request):
        """Add money to wallet"""
        amount = request.data.get('amount', 0)
        try:
            amount = Decimal(str(amount))
        except Exception:
            return Response({'error': 'Invalid amount.'}, status=400)
        if amount <= 0:
            return Response({'error': 'Amount must be greater than zero.'}, status=400)
        request.user.mmt_wallet_balance += amount
        request.user.save()
        return Response({'balance': str(request.user.mmt_wallet_balance)})


@method_decorator(csrf_exempt, name='dispatch')
class GoogleLoginView(APIView):
    """
    Verify a Google id_token and return a DRF auth token.
    Flow:
      1. Frontend loads Google Identity Services (GSI) script.
      2. User clicks "Continue with Google" → Google returns an id_token (JWT).
      3. Frontend POSTs { "id_token": "<jwt>" } to this endpoint.
      4. We verify the token with Google's tokeninfo endpoint.
      5. We find-or-create the user by email and return our own auth token.
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        id_token = request.data.get('id_token', '').strip()
        if not id_token:
            return Response({'error': 'id_token is required.'}, status=400)

        client_id = getattr(settings, 'GOOGLE_CLIENT_ID', '')
        if not client_id:
            return Response(
                {'error': 'Google login is not configured on this server. '
                          'Set GOOGLE_CLIENT_ID in your .env file.'},
                status=503,
            )

        # Verify the token with Google's public endpoint
        try:
            resp = http_requests.get(
                'https://oauth2.googleapis.com/tokeninfo',
                params={'id_token': id_token},
                timeout=10,
            )
        except Exception as e:
            return Response({'error': f'Could not reach Google servers: {e}'}, status=502)

        if resp.status_code != 200:
            return Response({'error': 'Invalid Google token. Please try again.'}, status=400)

        payload = resp.json()

        # Validate audience matches our client id
        if payload.get('aud') != client_id:
            return Response({'error': 'Token audience mismatch. Possible security issue.'}, status=400)

        email = payload.get('email', '').lower()
        if not email:
            return Response({'error': 'No email returned from Google.'}, status=400)

        if not payload.get('email_verified', False):
            return Response({'error': 'Google account email is not verified.'}, status=400)

        given_name  = payload.get('given_name', '')
        family_name = payload.get('family_name', '')
        name        = payload.get('name', '')
        picture     = payload.get('picture', '')

        # Find or create user
        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                'username': email.split('@')[0],
                'first_name': given_name,
                'last_name': family_name,
                'is_verified': True,
            }
        )

        if created:
            # New user — set unusable password (they'll always log in via Google)
            user.set_unusable_password()
            user.save()
        else:
            # Update name if it was blank before
            updated = False
            if not user.first_name and given_name:
                user.first_name = given_name
                updated = True
            if not user.last_name and family_name:
                user.last_name = family_name
                updated = True
            if updated:
                user.save()

        token, _ = Token.objects.get_or_create(user=user)
        return Response({
            'token': token.key,
            'user': UserSerializer(user).data,
            'created': created,
        }, status=201 if created else 200)

