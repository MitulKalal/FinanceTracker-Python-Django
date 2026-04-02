# Finance Tracker API

A Django REST API for managing transactions, analytics, exports, and role-based access.

## Stack

- Django 4.2
- Django REST Framework
- SimpleJWT
- django-filter
- drf-spectacular for OpenAPI, Swagger UI, and ReDoc

## Local Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

## API Docs

Once the server is running:

- Swagger UI: `http://localhost:8000/api/docs/swagger/`
- ReDoc: `http://localhost:8000/api/docs/redoc/`
- OpenAPI schema: `http://localhost:8000/api/schema/`
- Health check: `http://localhost:8000/api/health/`

The root URL `/` redirects to Swagger UI.

## Demo Accounts

After `python manage.py seed_data`:

- `admin_user` / `admin123`
- `analyst_user` / `analyst123`
- `viewer_user` / `viewer123`

## Main Endpoints

### Auth

- `POST /api/auth/login/`
- `POST /api/auth/refresh/`

### Users

- `GET /api/users/`
- `POST /api/users/register/`
- `GET /api/users/me/`
- `PATCH /api/users/me/`
- `GET /api/users/<id>/`
- `PATCH /api/users/<id>/`
- `DELETE /api/users/<id>/`

### Transactions

- `GET /api/transactions/`
- `POST /api/transactions/`
- `GET /api/transactions/<id>/`
- `PATCH /api/transactions/<id>/`
- `DELETE /api/transactions/<id>/`
- `GET /api/transactions/categories/`
- `POST /api/transactions/categories/`
- `GET /api/transactions/export/?format=csv`
- `GET /api/transactions/export/?format=json`

### Analytics

- `GET /api/analytics/overview/`
- `GET /api/analytics/recent/?days=30`
- `GET /api/analytics/categories/?type=expense`
- `GET /api/analytics/monthly/?year=2024`
- `GET /api/analytics/yearly/`

## Render Deployment

This repo includes Render-ready deployment files:

- `render.yaml`
- `build.sh`

### What Render will use

- Build command: `bash build.sh`
- Start command: `gunicorn finance_tracker.wsgi:application --bind 0.0.0.0:$PORT --workers $WEB_CONCURRENCY`
- Health check: `/api/health/`

### Environment variables used

- `SECRET_KEY`
- `DEBUG`
- `DATABASE_URL`
- `ALLOWED_HOSTS`
- `CSRF_TRUSTED_ORIGINS`
- `WEB_CONCURRENCY`
- `RENDER_EXTERNAL_HOSTNAME` is provided automatically by Render

### Deploy on Render

1. Push this repo to GitHub.
2. In Render, create a new Blueprint and point it to the repo.
3. Render will read `render.yaml`, create the web service and PostgreSQL database, and generate `SECRET_KEY`.
4. Once deployed, open:
   - `https://<your-service>.onrender.com/api/docs/swagger/`
   - `https://<your-service>.onrender.com/api/docs/redoc/`
   - `https://<your-service>.onrender.com/api/health/`
5. Use the Render Shell to optionally run:

```bash
python manage.py seed_data
python manage.py createsuperuser
```

## Testing

```bash
python manage.py test transactions
python manage.py test transactions.tests.test_docs
python manage.py spectacular --file schema.yaml --validate
```
