from django.shortcuts import render, get_object_or_404
from django.conf import settings
from hotels.models import Hotel, HotelAmenity
from holidays.models import HolidayPackage, HolidayCategory


_DESTINATIONS = [
    {'city': 'Goa',     'hotels': 320, 'starting_price': 1999},
    {'city': 'Mumbai',  'hotels': 510, 'starting_price': 2499},
    {'city': 'Delhi',   'hotels': 680, 'starting_price': 1799},
    {'city': 'Jaipur',  'hotels': 280, 'starting_price': 1299},
    {'city': 'Manali',  'hotels': 190, 'starting_price': 1599},
    {'city': 'Kerala',  'hotels': 420, 'starting_price': 2199},
    {'city': 'Agra',    'hotels': 150, 'starting_price':  999},
    {'city': 'Shimla',  'hotels': 220, 'starting_price': 1399},
]

_ROUTES = [
    {'from': 'Delhi',     'to': 'Mumbai',    'from_code': 'DEL', 'to_code': 'BOM', 'starting_price': 2499},
    {'from': 'Mumbai',    'to': 'Bangalore', 'from_code': 'BOM', 'to_code': 'BLR', 'starting_price': 1999},
    {'from': 'Delhi',     'to': 'Goa',       'from_code': 'DEL', 'to_code': 'GOI', 'starting_price': 3499},
    {'from': 'Chennai',   'to': 'Hyderabad', 'from_code': 'MAA', 'to_code': 'HYD', 'starting_price': 1599},
    {'from': 'Kolkata',   'to': 'Delhi',     'from_code': 'CCU', 'to_code': 'DEL', 'starting_price': 2799},
    {'from': 'Bangalore', 'to': 'Goa',       'from_code': 'BLR', 'to_code': 'GOI', 'starting_price': 2299},
]

# ── HOME ─────────────────────────────────────────────────────────────────────
def home(request):
    packages = HolidayPackage.objects.filter(is_active=True).order_by('-is_featured', 'price_per_person')[:12]
    return render(request, 'home.html', {
        'destinations': _DESTINATIONS,
        'routes': _ROUTES,
        'packages': packages,
    })

# ── AUTH ─────────────────────────────────────────────────────────────────────
def login_page(request):
    return render(request, 'auth/login.html', {
        'GOOGLE_CLIENT_ID': getattr(settings, 'GOOGLE_CLIENT_ID', ''),
    })


def register_page(request):
    return render(request, 'auth/register.html')

def profile_page(request):
    return render(request, 'auth/profile.html')

# ── FLIGHTS ──────────────────────────────────────────────────────────────────
def flight_search_page(request):
    return render(request, 'flights/search.html')

# ── HOTELS ───────────────────────────────────────────────────────────────────
def hotel_search_page(request):
    amenities = HotelAmenity.objects.all()
    property_types = ['HOTEL', 'RESORT', 'VILLA', 'HOSTEL', 'APARTMENT', 'GUESTHOUSE']
    return render(request, 'hotels/search.html', {
        'amenities': amenities,
        'property_types': property_types,
    })

def hotel_detail_page(request, pk):
    hotel = get_object_or_404(Hotel, pk=pk, is_active=True)
    return render(request, 'hotels/detail.html', {'hotel': hotel})

# ── TRAINS ───────────────────────────────────────────────────────────────────
def train_search_page(request):
    return render(request, 'trains/search.html')

# ── BUSES ────────────────────────────────────────────────────────────────────
def bus_search_page(request):
    return render(request, 'buses/search.html')

# ── HOLIDAYS ─────────────────────────────────────────────────────────────────
def holiday_list_page(request):
    categories = HolidayCategory.objects.all()
    packages = (
        HolidayPackage.objects
        .filter(is_active=True)
        .select_related('category')
        .order_by('-is_featured', 'price_per_person')
    )
    dest = request.GET.get('destination', '')
    if dest:
        packages = packages.filter(destination__icontains=dest)
    return render(request, 'holidays/list.html', {
        'categories': categories,
        'packages': packages,
    })

def holiday_detail_page(request, pk):
    package = get_object_or_404(HolidayPackage, pk=pk, is_active=True)
    return render(request, 'holidays/detail.html', {'package': package})

# ── BOOKINGS ─────────────────────────────────────────────────────────────────
def bookings_page(request):
    return render(request, 'bookings/list.html')

def booking_detail_page(request, booking_id):
    return render(request, 'bookings/detail.html', {'booking_id': booking_id})

# ── PAYMENT ──────────────────────────────────────────────────────────────────
def payment_page(request, booking_id):
    return render(request, 'payments/checkout.html', {'booking_id': booking_id})

# ── STATIC INFO PAGES ────────────────────────────────────────────────────────
_STATIC_CONTENT = {
    'about': {
        'title': 'About Us',
        'heading': 'About MakeMyTrip',
        'body': """
        <p>MakeMyTrip is India's leading online travel company, making travel accessible and affordable for millions of Indians.</p>
        <p style="margin-top:1rem">Founded with the mission to revolutionize the way India travels, we offer a one-stop platform for flights, hotels, holiday packages, trains, buses and more.</p>
        <h3 style="margin-top:1.5rem;margin-bottom:.5rem">Our Mission</h3>
        <p>To make travel simple, affordable and accessible for every Indian.</p>
        <h3 style="margin-top:1.5rem;margin-bottom:.5rem">What We Offer</h3>
        <ul style="padding-left:1.5rem;line-height:2">
          <li>Domestic & international flight bookings</li>
          <li>Hotel reservations across 14,000+ cities</li>
          <li>Holiday packages for all budgets</li>
          <li>Train and bus ticketing</li>
          <li>24/7 customer support</li>
        </ul>
        """,
    },
    'contact': {
        'title': 'Contact Us',
        'heading': 'Get in Touch',
        'body': """
        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:1.5rem;margin-bottom:1.5rem">
          <div style="background:#f8f9fa;padding:1.25rem;border-radius:8px;text-align:center">
            <i class="fa fa-phone" style="font-size:2rem;color:#05a6e0;margin-bottom:.75rem;display:block"></i>
            <strong>Phone Support</strong><br>
            <span style="color:#6c757d">1800-102-8747</span><br>
            <small style="color:#6c757d">Mon–Sat, 9am–9pm</small>
          </div>
          <div style="background:#f8f9fa;padding:1.25rem;border-radius:8px;text-align:center">
            <i class="fa fa-envelope" style="font-size:2rem;color:#05a6e0;margin-bottom:.75rem;display:block"></i>
            <strong>Email</strong><br>
            <span style="color:#6c757d">support@makemytrip.com</span>
          </div>
          <div style="background:#f8f9fa;padding:1.25rem;border-radius:8px;text-align:center">
            <i class="fa fa-comments" style="font-size:2rem;color:#05a6e0;margin-bottom:.75rem;display:block"></i>
            <strong>Live Chat</strong><br>
            <span style="color:#6c757d">Available 24/7</span>
          </div>
        </div>
        <p style="color:#6c757d;font-size:.9rem">For booking-related queries, please have your booking ID ready.</p>
        """,
    },
    'faq': {
        'title': 'Frequently Asked Questions',
        'heading': 'FAQs',
        'body': """
        <div style="border:1px solid #dee2e6;border-radius:8px;overflow:hidden">
          <details style="padding:1rem;border-bottom:1px solid #dee2e6">
            <summary style="font-weight:600;cursor:pointer">How do I cancel my booking?</summary>
            <p style="margin-top:.75rem;color:#555">Go to My Trips, find your booking, and click Cancel. Eligible bookings get a 50% refund credited to your MMT Wallet within 24 hours.</p>
          </details>
          <details style="padding:1rem;border-bottom:1px solid #dee2e6">
            <summary style="font-weight:600;cursor:pointer">How do I get a refund?</summary>
            <p style="margin-top:.75rem;color:#555">Refunds are credited to your MMT Wallet automatically. You can use the wallet balance for future bookings.</p>
          </details>
          <details style="padding:1rem;border-bottom:1px solid #dee2e6">
            <summary style="font-weight:600;cursor:pointer">What payment methods are accepted?</summary>
            <p style="margin-top:.75rem;color:#555">We accept all major credit/debit cards, UPI (GPay, PhonePe, Paytm), Net Banking, and MMT Wallet.</p>
          </details>
          <details style="padding:1rem;border-bottom:1px solid #dee2e6">
            <summary style="font-weight:600;cursor:pointer">How do I change my travel date?</summary>
            <p style="margin-top:.75rem;color:#555">Date changes depend on airline/hotel policy. Contact our support team with your booking ID for assistance.</p>
          </details>
          <details style="padding:1rem">
            <summary style="font-weight:600;cursor:pointer">Is it safe to pay on MakeMyTrip?</summary>
            <p style="margin-top:.75rem;color:#555">Yes. All transactions are secured with 256-bit SSL encryption. We are PCI-DSS compliant and never store your card details.</p>
          </details>
        </div>
        """,
    },
    'terms': {
        'title': 'Terms of Service',
        'heading': 'Terms of Service',
        'body': """
        <p style="color:#6c757d;margin-bottom:1rem">Last updated: January 2026</p>
        <h3 style="margin-bottom:.5rem">1. Acceptance of Terms</h3>
        <p style="color:#555;margin-bottom:1rem">By using MakeMyTrip you agree to these Terms of Service. If you do not agree, please do not use our services.</p>
        <h3 style="margin-bottom:.5rem">2. Booking Policy</h3>
        <p style="color:#555;margin-bottom:1rem">All bookings are subject to availability and confirmation. Prices are dynamic and may change until payment is complete.</p>
        <h3 style="margin-bottom:.5rem">3. Cancellation & Refunds</h3>
        <p style="color:#555;margin-bottom:1rem">Cancellations made through our platform are eligible for a 50% refund credited to MMT Wallet. Non-refundable fares are clearly marked.</p>
        <h3 style="margin-bottom:.5rem">4. User Responsibilities</h3>
        <p style="color:#555;margin-bottom:1rem">You are responsible for providing accurate passenger details. MakeMyTrip is not liable for denied boarding due to incorrect information.</p>
        <h3 style="margin-bottom:.5rem">5. Limitation of Liability</h3>
        <p style="color:#555">MakeMyTrip acts as an intermediary between users and travel service providers. We are not liable for service failures by third-party providers.</p>
        """,
    },
    'privacy': {
        'title': 'Privacy Policy',
        'heading': 'Privacy Policy',
        'body': """
        <p style="color:#6c757d;margin-bottom:1rem">Last updated: January 2026</p>
        <h3 style="margin-bottom:.5rem">Data We Collect</h3>
        <p style="color:#555;margin-bottom:1rem">We collect name, email, phone, payment info (tokenized), and travel preferences to provide our services.</p>
        <h3 style="margin-bottom:.5rem">How We Use Your Data</h3>
        <ul style="color:#555;padding-left:1.5rem;margin-bottom:1rem;line-height:2">
          <li>Process and confirm bookings</li>
          <li>Send booking confirmations and updates</li>
          <li>Personalise travel recommendations</li>
          <li>Improve our platform and services</li>
        </ul>
        <h3 style="margin-bottom:.5rem">Data Security</h3>
        <p style="color:#555;margin-bottom:1rem">Your data is encrypted in transit (TLS 1.3) and at rest. We do not sell your personal information to third parties.</p>
        <h3 style="margin-bottom:.5rem">Your Rights</h3>
        <p style="color:#555">You may request access to, correction of, or deletion of your data by contacting support@makemytrip.com.</p>
        """,
    },
    'cancellation': {
        'title': 'Cancellation Policy',
        'heading': 'Cancellation & Refund Policy',
        'body': """
        <div style="background:#fff3cd;border:1px solid #ffc107;border-radius:8px;padding:1rem;margin-bottom:1.5rem">
          <i class="fa fa-info-circle" style="color:#856404"></i>
          <strong style="color:#856404"> Standard Policy:</strong> 50% refund credited to MMT Wallet within 24 hours.
        </div>
        <h3 style="margin-bottom:.75rem">Flights</h3>
        <table style="width:100%;border-collapse:collapse;margin-bottom:1.5rem">
          <tr style="background:#f8f9fa"><th style="padding:10px;border:1px solid #dee2e6;text-align:left">Time Before Departure</th><th style="padding:10px;border:1px solid #dee2e6">Refund</th></tr>
          <tr><td style="padding:10px;border:1px solid #dee2e6">More than 24 hours</td><td style="padding:10px;border:1px solid #dee2e6;color:#28a745">50% of fare</td></tr>
          <tr><td style="padding:10px;border:1px solid #dee2e6">Less than 24 hours</td><td style="padding:10px;border:1px solid #dee2e6;color:#dc3545">Non-refundable</td></tr>
        </table>
        <h3 style="margin-bottom:.75rem">Hotels</h3>
        <p style="color:#555;margin-bottom:1.5rem">Free cancellation if cancelled 48+ hours before check-in. 50% penalty within 48 hours. Non-refundable rates are clearly marked.</p>
        <h3 style="margin-bottom:.75rem">Holiday Packages</h3>
        <p style="color:#555">Cancellations 7+ days before departure: 50% refund. Within 7 days: non-refundable. Contact support for group bookings.</p>
        """,
    },
}

def static_page(request, page):
    content = _STATIC_CONTENT.get(page, {
        'title': 'Page Not Found',
        'heading': 'Page Not Found',
        'body': '<p>This page does not exist.</p>',
    })
    return render(request, 'static_page.html', content)
