# MakeMyTrip Clone - Django REST API

## Features
- User auth (register/login/profile/wallet)
- Flight search, booking, seat selection
- Hotel search, room booking
- Train search & booking
- Bus search & booking
- Holiday packages
- Promo codes & discounts
- Razorpay + Wallet payments
- Reviews & ratings
- In-app notifications & price alerts
- Booking cancellation with refund

## Setup

```bash
cd travel
pip install -r requirements.txt
cp .env.example .env   # fill in your values
python manage.py migrate
python manage.py seed_data
python manage.py createsuperuser
python manage.py runserver
```

## API Endpoints

| Module | Base URL |
|---|---|
| Auth | `/api/auth/` |
| Flights | `/api/flights/` |
| Hotels | `/api/hotels/` |
| Trains | `/api/trains/` |
| Buses | `/api/buses/` |
| Holidays | `/api/holidays/` |
| Bookings | `/api/bookings/` |
| Payments | `/api/payments/` |
| Reviews | `/api/reviews/` |
| Notifications | `/api/notifications/` |
| Admin | `/admin/` |

## Key Auth Endpoints
- `POST /api/auth/register/` — Register
- `POST /api/auth/login/` — Login (returns token)
- `GET/PUT /api/auth/profile/` — User profile
- `GET/POST /api/auth/wallet/` — Wallet balance / top-up

## Search Examples
```
GET /api/flights/search/?origin=DEL&destination=BOM&date=2026-07-15&cabin_class=ECONOMY
GET /api/hotels/search/?city=Goa&min_price=1000&max_price=5000
GET /api/trains/search/?origin=NDLS&destination=CSTM
GET /api/buses/search/?origin=Delhi&destination=Jaipur&date=2026-07-15
GET /api/holidays/packages/?destination=Goa&includes_flight=true
```
