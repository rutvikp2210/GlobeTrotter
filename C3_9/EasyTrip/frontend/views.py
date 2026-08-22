import json

from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from accounts.models import User
from bookings.models import Booking
from payments import services as payment_services
from payments.services import PaymentError
from payments.models import Payment


def home(request):
    return render(request, 'frontend/home.html')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('frontend:home')

    error = None
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        password = request.POST.get('password', '')
        password2 = request.POST.get('password2', '')

        if not username or not email or not phone or not password:
            error = 'Please fill in every field.'
        elif password != password2:
            error = "Passwords didn't match."
        elif User.objects.filter(username=username).exists():
            error = 'That username is already taken.'
        elif User.objects.filter(email=email).exists():
            error = 'An account with that email already exists.'
        else:
            user = User.objects.create_user(
                username=username, email=email, phone=phone, password=password,
            )
            auth_login(request, user)
            return redirect('frontend:home')

    return render(request, 'frontend/register.html', {'error': error})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('frontend:home')

    error = None
    next_url = request.GET.get('next') or request.POST.get('next') or 'frontend:home'
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            auth_login(request, user)
            return redirect(next_url)
        error = 'Incorrect username or password.'

    return render(request, 'frontend/login.html', {'error': error, 'next': next_url})


@require_POST
def logout_view(request):
    auth_logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('frontend:home')


@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user)
    return render(request, 'frontend/my_bookings.html', {'bookings': bookings})


@login_required
def booking_detail(request, pk):
    booking = get_object_or_404(Booking, pk=pk, user=request.user)
    paid = request.GET.get('paid') == '1'
    return render(request, 'frontend/booking_detail.html', {'booking': booking, 'paid': paid})


@login_required
def payment_page(request, pk):
    booking = get_object_or_404(Booking, pk=pk, user=request.user)
    error = request.GET.get('error')
    return render(request, 'frontend/payment.html', {
        'booking': booking,
        'wallet_balance': request.user.mmt_wallet_balance,
        'error': error,
    })


@login_required
def cancel_booking(request, pk):
    booking = get_object_or_404(Booking, pk=pk, user=request.user)
    if request.method == 'POST' and booking.status in ('PENDING', 'CONFIRMED'):
        from bookings.services import cancel_booking as cancel_booking_service
        cancel_booking_service(booking, reason=request.POST.get('reason', ''))
    return redirect('frontend:booking_detail', pk=pk)


# ---------------------------------------------------------------------------
# Thin JSON endpoints used by the payment page's JS. These call the exact
# same `payments.services` functions the DRF API views call — no separate
# code path, so the fixes in services.py apply everywhere.
# ---------------------------------------------------------------------------


@login_required
@require_POST
def api_create_order(request):
    data = json.loads(request.body)
    booking = get_object_or_404(Booking, pk=data['booking_id'], user=request.user)
    try:
        payment = payment_services.create_payment_order(booking, data['payment_method'])
    except PaymentError as exc:
        return JsonResponse({'detail': str(exc)}, status=400)

    from django.conf import settings
    return JsonResponse({
        'id': payment.pk,
        'razorpay_order_id': payment.razorpay_order_id,
        'razorpay_key_id': settings.RAZORPAY_KEY_ID,
        'amount': str(payment.amount),
    })


@login_required
@require_POST
def api_verify_payment(request):
    data = json.loads(request.body)
    payment = get_object_or_404(Payment, pk=data['payment_id'], user=request.user)
    if payment.razorpay_order_id != data['razorpay_order_id']:
        return JsonResponse({'detail': 'Order ID mismatch.'}, status=400)
    try:
        payment_services.confirm_razorpay_payment(
            payment, data['razorpay_payment_id'], data['razorpay_signature'],
        )
    except PaymentError as exc:
        return JsonResponse({'detail': str(exc)}, status=400)
    return JsonResponse({'status': 'ok'})


@login_required
@require_POST
def api_wallet_pay(request):
    data = json.loads(request.body)
    payment = get_object_or_404(Payment, pk=data['payment_id'], user=request.user)
    try:
        payment_services.pay_with_wallet(payment)
    except PaymentError as exc:
        return JsonResponse({'detail': str(exc)}, status=400)
    return JsonResponse({'status': 'ok'})
