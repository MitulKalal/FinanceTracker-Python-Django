# Finance Tracker — Django Backend

A Python/Django REST API for managing personal and organizational financial records. Built as part of a backend assessment, it covers transaction management, analytics/summaries, and role-based access control.

---

## Tech Stack

- **Framework:** Django 4.2 + Django REST Framework
- **Database:** SQLite (file-based, zero config — easy to swap for Postgres)
- **Auth:** JWT via `djangorestframework-simplejwt`
- **Filtering:** `django-filter`

---

## Project Structure

```
finance_tracker/
├── finance_tracker/        # Django project config (settings, root urls)
├── users/                  # Custom user model, auth views, role permissions
├── transactions/           # Transaction + Category models, CRUD endpoints
│   └── management/
│       └── commands/
│           └── seed_data.py    # Demo data seeder
└── analytics/              # Summary and analytics service layer + views
```

The `analytics/services.py` file intentionally holds all aggregation/summary logic separately from the views. Views just call service functions and return responses — keeps things easy to test and reason about.

---

## Setup

```bash
# 1. Clone and enter the project
git clone <repo-url>
cd finance_tracker

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up environment variables
cp .env.example .env
# Edit .env if needed — defaults work fine for local dev

# 5. Run migrations
python manage.py migrate

# 6. Seed demo data (optional but recommended)
python manage.py seed_data

# 7. Run the test suite
python manage.py test transactions

# 8. Start the dev server
python manage.py runserver
```

The API will be live at `http://localhost:8000/`.

---

## Demo Accounts (after seeding)

| Username       | Password     | Role     | Can do                                      |
|----------------|--------------|----------|---------------------------------------------|
| `admin_user`   | `admin123`   | Admin    | Everything — CRUD, user management          |
| `analyst_user` | `analyst123` | Analyst  | View, filter, analytics — cannot delete     |
| `viewer_user`  | `viewer123`  | Viewer   | View transactions and basic overview only   |

---

## API Reference

### Auth

| Method | Endpoint                  | Description                  |
|--------|---------------------------|------------------------------|
| POST   | `/api/auth/login/`        | Get access + refresh tokens  |
| POST   | `/api/auth/refresh/`      | Refresh access token         |

**Login example:**
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "admin_user", "password": "admin123"}'
```

All subsequent requests need the `Authorization: Bearer <access_token>` header.

---

### Users

| Method | Endpoint              | Role Required | Description            |
|--------|-----------------------|---------------|------------------------|
| GET    | `/api/users/`         | Admin         | List all users         |
| POST   | `/api/users/register/`| Admin         | Create a new user      |
| GET    | `/api/users/me/`      | Any           | View your own profile  |
| PATCH  | `/api/users/me/`      | Any           | Update your profile    |
| GET    | `/api/users/<id>/`    | Admin         | Get a specific user    |
| PATCH  | `/api/users/<id>/`    | Admin         | Update a user's role   |
| DELETE | `/api/users/<id>/`    | Admin         | Delete a user          |

---

### Transactions

| Method | Endpoint                    | Role Required      | Description              |
|--------|-----------------------------|--------------------|--------------------------|
| GET    | `/api/transactions/`        | Any                | List transactions        |
| POST   | `/api/transactions/`        | Analyst / Admin    | Create a transaction     |
| GET    | `/api/transactions/<id>/`   | Any (own or admin) | Get one transaction      |
| PATCH  | `/api/transactions/<id>/`   | Analyst / Admin    | Update a transaction     |
| DELETE | `/api/transactions/<id>/`   | Admin              | Delete a transaction     |
| GET    | `/api/transactions/categories/`    | Any         | List categories          |
| POST   | `/api/transactions/categories/`    | Admin       | Create a category        |

#### Filtering & Search

Append query parameters to `/api/transactions/`:

```
?transaction_type=expense
?category=3
?date_from=2024-01-01&date_to=2024-06-30
?month=3&year=2024
?amount_min=100&amount_max=500
?search=grocery
?ordering=-amount
?page=2
```

---

### Analytics

| Method | Endpoint                       | Role Required | Description                      |
|--------|--------------------------------|---------------|----------------------------------|
| GET    | `/api/analytics/overview/`     | Any           | Balance, income, expenses totals |
| GET    | `/api/analytics/recent/`       | Any           | Last N days summary + transactions |
| GET    | `/api/analytics/categories/`   | Analyst+      | Spend/income by category         |
| GET    | `/api/analytics/monthly/`      | Analyst+      | Month-by-month breakdown         |
| GET    | `/api/analytics/yearly/`       | Analyst+      | Year-over-year summary           |

**Examples:**
```bash
# Overview (works for all roles)
curl http://localhost:8000/api/analytics/overview/ \
  -H "Authorization: Bearer <token>"

# Category breakdown for expenses only
curl "http://localhost:8000/api/analytics/categories/?type=expense" \
  -H "Authorization: Bearer <token>"

# Monthly totals for 2024
curl "http://localhost:8000/api/analytics/monthly/?year=2024" \
  -H "Authorization: Bearer <token>"

# Recent 7 days
curl "http://localhost:8000/api/analytics/recent/?days=7" \
  -H "Authorization: Bearer <token>"
```

---

## Role-Based Access Summary

| Feature                   | Viewer | Analyst | Admin |
|---------------------------|--------|---------|-------|
| View own transactions     | ✅     | ✅      | ✅    |
| View all transactions     | ❌     | ✅      | ✅    |
| Create transactions       | ❌     | ✅      | ✅    |
| Edit transactions         | ❌     | ✅*     | ✅    |
| Delete transactions       | ❌     | ❌      | ✅    |
| Basic analytics (overview)| ✅     | ✅      | ✅    |
| Detailed analytics        | ❌     | ✅      | ✅    |
| Manage users              | ❌     | ❌      | ✅    |

*Analysts can only edit transactions they created, unless they're an admin.

---

## Transaction Fields

| Field              | Type          | Notes                            |
|--------------------|---------------|----------------------------------|
| `amount`           | Decimal       | Must be > 0                      |
| `transaction_type` | String        | `income` or `expense`            |
| `category`         | FK (optional) | Category ID                      |
| `date`             | Date          | Cannot be a future date          |
| `notes`            | String        | Optional free-text description   |

---

## Assumptions Made

1. **Viewers see only their own data.** Since viewers are typically end-users (not auditors), scoping them to their own records made the most sense. Analysts/admins see all records.

2. **Soft delete wasn't needed.** The brief didn't mention audit trails, so hard deletes are fine for this scope.

3. **SQLite is the right call here.** Easy to run locally with zero setup. The ORM abstracts it — switching to Postgres is just a settings change.

4. **Categories are shared globally** (not per-user). One shared category list keeps things simple and consistent across users.

5. **No email verification.** Auth is kept simple — username/password + JWT. Adding email flows would be straightforward with Django's built-in tooling.

6. **Future-dated transactions are rejected.** Seems like a sensible validation rule for a finance tracker.

---

## Running Tests

```bash
# Run all tests
python manage.py test transactions

# Run a specific test class
python manage.py test transactions.tests.test_transactions.AnalyticsAPITests

# Run with verbosity for more detail
python manage.py test transactions --verbosity=2
```

The test suite covers:
- Transaction CRUD with role-based access (viewer / analyst / admin)
- All input validation rules (zero amount, negative, future date, invalid type)
- Filter logic (type, amount range, date range)
- Analytics endpoints and access per role
- CSV and JSON export including filter passthrough
- User management and authentication

---

## Running the Admin Panel

```bash
# Create a superuser if you didn't use seed_data
python manage.py createsuperuser

# Visit
http://localhost:8000/admin/
```

---

## Notes on Code Organization

- **`analytics/services.py`** — all business logic for summaries lives here. Views are thin wrappers that call these functions. This makes the logic easy to test independently.
- **`users/permissions.py`** — custom DRF permission classes that map to the three roles. Keeping them in one place means role changes are easy to apply globally.
- **`transactions/filters.py`** — `django-filter` FilterSet keeps filter logic out of the views entirely.
- Settings use `python-decouple` so secrets stay out of source control.
#   F i n a n c e T r a c k e r - P y t h o n - D j a n g o  
 