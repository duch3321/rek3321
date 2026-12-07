# FinTrack (REK)

A Django personal finance tracker for recording income and expenses, managing savings goals, and reviewing spending — with desktop and mobile-adaptive UI.

## Run locally

Python 3.10 or newer is recommended. From this directory:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/ and create an account. The local database is `db.sqlite3`.

If you already have the supplied virtual environment, activate it instead:

```sh
. venv/bin/activate
python manage.py migrate
python manage.py runserver
```

## Configuration

Settings can be supplied through environment variables:

- `DJANGO_SECRET_KEY`: secret key; generate and set a private random value before deployment.
- `DJANGO_DEBUG`: defaults to `true` for local development. Set to `false` in deployment.
- `DJANGO_ALLOWED_HOSTS`: comma-separated hostnames; defaults to `127.0.0.1,localhost`. (`RENDER_EXTERNAL_HOSTNAME` and `RAILWAY_PUBLIC_DOMAIN` are also detected automatically.)
- `DJANGO_CSRF_TRUSTED_ORIGINS`: comma-separated full HTTPS origins (e.g. `https://your-app.onrender.com`). Auto-derived from non-local `ALLOWED_HOSTS` if omitted.
- `DATABASE_URL`: PostgreSQL connection string (used automatically when set, e.g. on Render/Railway).
- `DJANGO_DB_SSL_REQUIRE`: set to `true` if your managed Postgres requires SSL.
- `DJANGO_DATABASE_PATH`: SQLite database path when `DATABASE_URL` is not set; defaults to `db.sqlite3` in this directory.
- `DJANGO_TIME_ZONE`: defaults to `Asia/Bishkek`.
- `DJANGO_SECURE_COOKIES`: defaults to `true` when `DJANGO_DEBUG=false`. Set to `false` only if serving over plain HTTP (not recommended for public deployment).
- `DJANGO_SECURE_SSL_REDIRECT`: defaults to `false` (platforms like Render/Railway/Nginx already redirect HTTP to HTTPS).

## Deployment

### Option 1: Render (recommended)

1. Push the repository to GitHub (`.gitignore` excludes `venv/`, `db.sqlite3`, etc.).
2. In Render, create a **PostgreSQL** database (so data persists across deploys), then create a **Web Service** linked to your repo:
   - **Build Command**: `pip install -r requirements.txt && python manage.py collectstatic --noinput`
   - **Start Command**: `python manage.py migrate --noinput && gunicorn financetracker.wsgi:application --bind 0.0.0.0:$PORT --workers 2`
   - **Health Check Path**: `/healthz/`
3. Add Environment Variables:
   - `DJANGO_DEBUG=false`
   - `DJANGO_SECRET_KEY=<long-random-secret>`
   - `DATABASE_URL=<Internal Database URL from Render Postgres>`

### Option 2: Railway

1. Push to GitHub and create a new Railway project from the repo.
2. Add a **PostgreSQL** service in the same project and link `DATABASE_URL`.
3. Set `DJANGO_DEBUG=false` and `DJANGO_SECRET_KEY=<long-random-secret>`.
4. Build command / deploy uses `Procfile` (`collectstatic` can be added as a build command: `python manage.py collectstatic --noinput`).

### Option 3: Docker / VPS

```sh
docker build -t financetracker .
docker run -d -p 8000:8000 \
  -e DJANGO_DEBUG=false \
  -e DJANGO_SECRET_KEY="replace-with-strong-secret" \
  -e DJANGO_ALLOWED_HOSTS="your-domain.com" \
  -e DJANGO_CSRF_TRUSTED_ORIGINS="https://your-domain.com" \
  -e DJANGO_DATABASE_PATH="/data/db.sqlite3" \
  -v financetracker_data:/data \
  financetracker
```

Put Nginx or Caddy in front with HTTPS enabled, forwarding to port `8000`.

## Recurring transactions

Due items are created by running:

```sh
python manage.py process_recurring
```

Schedule this command once daily (e.g. a cron job or Render Cron Job) if you use recurring transactions.
