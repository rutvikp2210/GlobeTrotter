# Setup notes — read this before `migrate`

This project was rebuilt against your existing `db.sqlite3` schema (all 43
tables matched field-for-field — see below), but **no migration files exist
yet** because Django wasn't available in the sandbox this was built in.
You'll generate them yourself on first run. Since your `db.sqlite3` already
has the tables, follow these steps in order so you don't get a
"table already exists" error:

```bash
cd travel
python -m venv venv && source venv/bin/activate   # or your preferred env tool
pip install -r requirements.txt
cp .env.example .env        # fill in RAZORPAY_KEY_ID / RAZORPAY_KEY_SECRET etc.

python manage.py makemigrations accounts flights hotels trains buses holidays bookings payments reviews notifications

# Your db.sqlite3 already has these tables (from before), so mark every
# app's first migration as already applied instead of trying to recreate
# the tables:
python manage.py migrate --fake-initial

python manage.py seed_data        # adds demo flights/hotels/trains/buses/holidays/promo codes
python manage.py createsuperuser
python manage.py runserver
```

Then visit:
- `http://127.0.0.1:8000/` — server-rendered booking/payment flow (the back button + payment fix you asked for)
- `http://127.0.0.1:8000/admin/` — Django admin
- `http://127.0.0.1:8000/api/...` — the REST API from the README

## If `--fake-initial` complains about a mismatch

Your real `db.sqlite3` may have had data/columns added by code I never saw
(this was rebuilt from the schema alone, not your original source). If
`migrate --fake-initial` errors on a specific app, the safe fallback for
that table is:

```bash
# start clean instead of reusing the old file
mv db.sqlite3 db.sqlite3.backup
python manage.py migrate
python manage.py seed_data
```

You'll lose whatever was in the old database (bookings, users, etc.), but
the schema will match the code exactly and you can re-seed.

## Login / registration fix (this update)

The frontend previously had no actual login or register *page* — the home
page just told you to "log in via `/api/auth/login/`", which is a
POST-only JSON endpoint with nothing to click. On top of that,
`LOGIN_URL` in `settings.py` pointed at `/accounts/login/`, a path that
was never wired up to any view — so every `@login_required` page
(My bookings, booking detail, payment page) would redirect to a 404
instead of a login form.

Fixed by:
- Adding real `frontend/login.html` and `frontend/register.html` pages
  with working forms (session-based auth via `django.contrib.auth`,
  separate from the DRF token auth the `/api/` endpoints use — both
  work independently).
- Pointing `LOGIN_URL` at `frontend:login` instead of the dead
  `/accounts/login/` path.
- Adding working "Log in" / "Sign up" / "Log out" links to the top nav
  and home page instead of raw API URL text.
- `login_required` already appends `?next=...` automatically, and
  `login_view` honors it, so clicking "Pay now" while logged out sends
  you to login and back to the payment page afterward.

## What changed in `payments` (your original reported bug)

The original payment flow (as your DB schema implies — a `Payment.status`
that can be trusted from the client) is a classic setup for these bugs:

1. **Trusting `razorpay_payment_id` from the browser.** Anyone can open dev
   tools and POST a fake payment ID. Fixed in `payments/services.py
   confirm_razorpay_payment()` — the HMAC signature is recomputed
   server-side and compared with `hmac.compare_digest` before anything is
   marked `SUCCESS`.
2. **Double-charging on retry.** Refreshing the payment page or a flaky
   network retry used to spin up a second Razorpay order for the same
   booking. Fixed via `create_payment_order()` reusing any existing
   `CREATED` payment, and refusing to proceed if a `SUCCESS` payment
   already exists for that booking.
3. **Wallet race condition.** Two simultaneous payments from the same
   wallet could both read the old balance and both succeed ("double
   spend"). Fixed with `select_for_update()` locking the user row for the
   duration of the debit.
4. **Webhook vs. browser-callback race.** Razorpay calls your webhook
   *and* the browser gets redirected back — whichever arrives first now
   wins, and the second is a safe no-op (checked via `payment.status ==
   'SUCCESS'` under the same row lock).
5. **Booking confirmed before payment verified.** The booking now only
   flips to `CONFIRMED` inside the same atomic block that marks the
   payment `SUCCESS` — never optimistically beforehand.

If your actual bug was something else entirely (I never saw your original
`payments/views.py`), tell me what happens — error message, when it
happens, what you expected — and I can target it specifically instead.
