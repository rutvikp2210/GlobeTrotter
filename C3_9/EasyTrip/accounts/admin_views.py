"""
Admin-only API views — all require is_staff=True.
"""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser, AllowAny
from rest_framework.authtoken.models import Token
from rest_framework import generics, status
from django.db.models import Sum, Count, Avg, Q
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal

from .models import User
from .serializers import UserSerializer
from bookings.models import Booking, PromoCode
from bookings.serializers import BookingSerializer, PromoCodeSerializer
from payments.models import Payment
from payments.serializers import PaymentSerializer
from holidays.models import HolidayPackage, HolidayCategory
from holidays.serializers import HolidayPackageListSerializer, HolidayCategorySerializer
from flights.models import Flight, Airline, Airport
from hotels.models import Hotel
from trains.models import Train
from buses.models import Bus


class AdminLoginView(APIView):
    """Admin-only direct login — no OTP required."""
    permission_classes = [AllowAny]

    def post(self, request):
        from .serializers import LoginSerializer
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        if not user.is_staff:
            return Response({'error': 'Admin access only.'}, status=status.HTTP_403_FORBIDDEN)
        token, _ = Token.objects.get_or_create(user=user)
        return Response({'token': token.key, 'user': UserSerializer(user).data})


class AdminRequired(IsAuthenticated):
    def has_permission(self, request, view):
        return super().has_permission(request, view) and request.user.is_staff


# ── DASHBOARD ────────────────────────────────────────────────────────────────
class AdminDashboardView(APIView):
    permission_classes = [AdminRequired]

    def get(self, request):
        now = timezone.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        week_ago  = now - timedelta(days=7)
        month_ago = now - timedelta(days=30)

        bookings = Booking.objects.all()
        payments = Payment.objects.filter(status='SUCCESS')

        # Core stats
        total_bookings   = bookings.count()
        total_users      = User.objects.count()
        total_revenue    = payments.aggregate(t=Sum('amount'))['t'] or Decimal('0')
        active_packages  = HolidayPackage.objects.filter(is_active=True).count()

        # Today
        today_bookings = bookings.filter(created_at__gte=today_start).count()
        today_revenue  = payments.filter(created_at__gte=today_start).aggregate(t=Sum('amount'))['t'] or Decimal('0')

        # This week
        week_bookings  = bookings.filter(created_at__gte=week_ago).count()
        week_revenue   = payments.filter(created_at__gte=week_ago).aggregate(t=Sum('amount'))['t'] or Decimal('0')

        # Booking status breakdown
        status_counts = {
            s: bookings.filter(status=s).count()
            for s in ['CONFIRMED', 'PENDING', 'CANCELLED', 'COMPLETED']
        }

        # Booking type breakdown
        type_counts = {}
        for t in ['FLIGHT', 'HOTEL', 'TRAIN', 'BUS', 'HOLIDAY']:
            type_counts[t] = bookings.filter(booking_type=t).count()

        # Revenue last 7 days (daily)
        daily_revenue = []
        for i in range(6, -1, -1):
            day = now - timedelta(days=i)
            day_start = day.replace(hour=0, minute=0, second=0, microsecond=0)
            day_end   = day_start + timedelta(days=1)
            rev = payments.filter(created_at__gte=day_start, created_at__lt=day_end).aggregate(t=Sum('amount'))['t'] or 0
            daily_revenue.append({
                'date':    day.strftime('%d %b'),
                'revenue': float(rev),
                'bookings': bookings.filter(created_at__gte=day_start, created_at__lt=day_end).count(),
            })

        # Recent bookings
        recent_bookings = BookingSerializer(
            bookings.select_related('user').order_by('-created_at')[:5], many=True
        ).data

        # Recent signups
        recent_users = UserSerializer(
            User.objects.order_by('-date_joined')[:5], many=True
        ).data

        return Response({
            'stats': {
                'total_bookings':  total_bookings,
                'total_users':     total_users,
                'total_revenue':   float(total_revenue),
                'active_packages': active_packages,
                'today_bookings':  today_bookings,
                'today_revenue':   float(today_revenue),
                'week_bookings':   week_bookings,
                'week_revenue':    float(week_revenue),
            },
            'status_breakdown': status_counts,
            'type_breakdown':   type_counts,
            'daily_revenue':    daily_revenue,
            'recent_bookings':  recent_bookings,
            'recent_users':     recent_users,
        })


# ── USERS ────────────────────────────────────────────────────────────────────
class AdminUserListView(generics.ListAPIView):
    serializer_class = UserSerializer
    permission_classes = [AdminRequired]

    def get_queryset(self):
        qs = User.objects.all().order_by('-date_joined')
        q  = self.request.query_params.get('q', '')
        if q:
            qs = qs.filter(Q(username__icontains=q) | Q(email__icontains=q) |
                           Q(first_name__icontains=q) | Q(last_name__icontains=q))
        return qs


class AdminUserDetailView(APIView):
    permission_classes = [AdminRequired]

    def get(self, request, pk):
        user = User.objects.get(pk=pk)
        bookings = Booking.objects.filter(user=user)
        return Response({
            'user': UserSerializer(user).data,
            'total_bookings': bookings.count(),
            'total_spent': float(Payment.objects.filter(user=user, status='SUCCESS').aggregate(t=Sum('amount'))['t'] or 0),
            'recent_bookings': BookingSerializer(bookings.order_by('-created_at')[:5], many=True).data,
        })

    def patch(self, request, pk):
        user = User.objects.get(pk=pk)
        # Allow toggling is_active, is_verified, wallet top-up
        if 'is_active' in request.data:
            user.is_active = request.data['is_active']
        if 'is_verified' in request.data:
            user.is_verified = request.data['is_verified']
        if 'wallet_amount' in request.data:
            user.mmt_wallet_balance += Decimal(str(request.data['wallet_amount']))
        user.save()
        return Response(UserSerializer(user).data)


# ── BOOKINGS ─────────────────────────────────────────────────────────────────
class AdminBookingListView(generics.ListAPIView):
    serializer_class = BookingSerializer
    permission_classes = [AdminRequired]

    def get_queryset(self):
        qs = Booking.objects.select_related('user').order_by('-created_at')
        status = self.request.query_params.get('status')
        btype  = self.request.query_params.get('type')
        q      = self.request.query_params.get('q', '')
        if status: qs = qs.filter(status=status.upper())
        if btype:  qs = qs.filter(booking_type=btype.upper())
        if q:      qs = qs.filter(Q(booking_id__icontains=q) | Q(user__username__icontains=q) | Q(user__email__icontains=q))
        return qs


class AdminBookingDetailView(APIView):
    permission_classes = [AdminRequired]

    def get(self, request, booking_id):
        booking = Booking.objects.select_related('user').get(booking_id=booking_id)
        return Response(BookingSerializer(booking).data)

    def patch(self, request, booking_id):
        booking = Booking.objects.get(booking_id=booking_id)
        if 'status' in request.data:
            booking.status = request.data['status']
            booking.save()
        return Response(BookingSerializer(booking).data)


# ── PAYMENTS ─────────────────────────────────────────────────────────────────
class AdminPaymentListView(generics.ListAPIView):
    serializer_class = PaymentSerializer
    permission_classes = [AdminRequired]

    def get_queryset(self):
        qs = Payment.objects.select_related('user', 'booking').order_by('-created_at')
        status = self.request.query_params.get('status')
        method = self.request.query_params.get('method')
        if status: qs = qs.filter(status=status.upper())
        if method: qs = qs.filter(payment_method=method.upper())
        return qs


# ── PROMO CODES ──────────────────────────────────────────────────────────────
class AdminPromoListView(generics.ListCreateAPIView):
    serializer_class = PromoCodeSerializer
    permission_classes = [AdminRequired]
    queryset = PromoCode.objects.all().order_by('-id')


class AdminPromoDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = PromoCodeSerializer
    permission_classes = [AdminRequired]
    queryset = PromoCode.objects.all()


# ── HOLIDAY PACKAGES ─────────────────────────────────────────────────────────
class AdminPackageListView(APIView):
    permission_classes = [AdminRequired]

    def get(self, request):
        qs = HolidayPackage.objects.select_related('category').order_by('-id')
        q = request.query_params.get('q', '')
        if q: qs = qs.filter(Q(title__icontains=q) | Q(destination__icontains=q))
        return Response(HolidayPackageListSerializer(qs, many=True, context={'request': request}).data)

    def post(self, request):
        from holidays.serializers import HolidayPackageDetailSerializer
        s = HolidayPackageDetailSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        pkg = s.save()
        return Response(HolidayPackageListSerializer(pkg, context={'request': request}).data, status=201)


class AdminPackageDetailView(APIView):
    permission_classes = [AdminRequired]

    def patch(self, request, pk):
        from holidays.serializers import HolidayPackageDetailSerializer
        pkg = HolidayPackage.objects.get(pk=pk)
        s = HolidayPackageDetailSerializer(pkg, data=request.data, partial=True)
        s.is_valid(raise_exception=True)
        s.save()
        return Response(HolidayPackageListSerializer(pkg, context={'request': request}).data)

    def delete(self, request, pk):
        HolidayPackage.objects.get(pk=pk).delete()
        return Response(status=204)


# ── ANALYTICS ────────────────────────────────────────────────────────────────
class AdminAnalyticsView(APIView):
    permission_classes = [AdminRequired]

    def get(self, request):
        now = timezone.now()
        payments = Payment.objects.filter(status='SUCCESS')

        # Monthly revenue last 6 months
        monthly = []
        for i in range(5, -1, -1):
            m_start = (now - timedelta(days=30 * i)).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            m_end   = (m_start + timedelta(days=32)).replace(day=1)
            rev = payments.filter(created_at__gte=m_start, created_at__lt=m_end).aggregate(t=Sum('amount'))['t'] or 0
            cnt = Booking.objects.filter(created_at__gte=m_start, created_at__lt=m_end).count()
            monthly.append({'month': m_start.strftime('%b %Y'), 'revenue': float(rev), 'bookings': cnt})

        # Top destinations
        from django.db.models import Count as DCount
        from bookings.models import HolidayBooking
        top_dest = (
            HolidayBooking.objects
            .values('package__destination')
            .annotate(count=DCount('id'))
            .order_by('-count')[:5]
        )

        # Payment method breakdown
        method_breakdown = {}
        for m in ['CARD', 'UPI', 'NET_BANKING', 'WALLET', 'EMI']:
            method_breakdown[m] = payments.filter(payment_method=m).count()

        # User growth last 7 days
        user_growth = []
        for i in range(6, -1, -1):
            day = now - timedelta(days=i)
            d_start = day.replace(hour=0, minute=0, second=0, microsecond=0)
            d_end   = d_start + timedelta(days=1)
            user_growth.append({
                'date':  day.strftime('%d %b'),
                'users': User.objects.filter(date_joined__gte=d_start, date_joined__lt=d_end).count(),
            })

        return Response({
            'monthly_revenue':    monthly,
            'top_destinations':   list(top_dest),
            'payment_methods':    method_breakdown,
            'user_growth':        user_growth,
            'avg_booking_value':  float(payments.aggregate(a=Avg('amount'))['a'] or 0),
            'total_revenue':      float(payments.aggregate(t=Sum('amount'))['t'] or 0),
            'confirmed_rate':     round(
                Booking.objects.filter(status='CONFIRMED').count() /
                max(Booking.objects.count(), 1) * 100, 1
            ),
        })
