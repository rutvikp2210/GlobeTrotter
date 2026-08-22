# TravelEase — React Frontend

This is a single-page React app (Vite + React Router) that talks to the
existing Django REST API. It replaces the old server-rendered pages as the
primary UI — the Django backend itself is untouched.

## Run it

**1. Start the Django backend first** (from the `travel/` project root, see
the main `README.md` / `SETUP_NOTES.md`):

```bash
cd travel
python manage.py runserver          # http://127.0.0.1:8000
```

**2. Start the React frontend** (in a second terminal, from `travel/frontend/`):

```bash
cd travel/frontend
npm install
npm run dev                         # http://localhost:3000
```

Open `http://localhost:3000`. In dev mode, Vite proxies `/api/*` and
`/media/*` requests to `http://localhost:8000` (see `vite.config.js`), so no
CORS setup is needed and no backend changes are required.

## Building for production

```bash
npm run build
```

This outputs static files to `frontend/dist/`. You can serve them with any
static file server, or point Django's `STATICFILES_DIRS` at the build output
if you want Django to serve the compiled SPA — this is optional and not
required for local development.

## How it connects to the backend

All API calls live in `src/api/index.js` and are grouped by feature
(`authAPI`, `flightsAPI`, `hotelsAPI`, `trainsAPI`, `busesAPI`,
`holidaysAPI`, `bookingsAPI`, `paymentsAPI`, `reviewsAPI`,
`notificationsAPI`, `mlAPI`). Every endpoint there maps 1:1 to a URL defined
in the Django app's `urls.py` files under `/api/...` — nothing on the
backend needed to change for the React app to work.

Auth uses DRF's token authentication: on login/register the backend returns
a token, which is stored in `localStorage` and attached to every subsequent
request as an `Authorization: Token <key>` header (see the axios interceptor
in `src/api/index.js`).
