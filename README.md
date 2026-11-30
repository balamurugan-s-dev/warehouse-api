# Warehouse Management System API

A Django REST Framework API for managing a 5×5 grid warehouse with shuttle-based pallet transfer.

## Supported Runtime

- **Python**: 3.11+ (verified on Python 3.14)

## Local Setup

Create an uncommitted `.env` file in the API repository root before running `seed_demo`. Django loads this file through `python-dotenv`. Use your own local demo credentials; do not put real credentials in the README or commit the `.env` file.

```dotenv
EVAL_ADMIN_USERNAME=demo_admin
EVAL_ADMIN_PASSWORD=replace-with-your-local-admin-password
EVAL_AUDITOR_USERNAME=demo_auditor
EVAL_AUDITOR_PASSWORD=replace-with-your-local-auditor-password
EVAL_TECHNICIAN_USERNAME=demo_technician
EVAL_TECHNICIAN_PASSWORD=replace-with-your-local-technician-password
```

Then install dependencies, migrate, seed the demo data, and start the API:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate --noinput
python manage.py seed_demo
python manage.py runserver 127.0.0.1:8000 --noreload
```

## Environment Variables

| Variable | Description | Default |
| --- | --- | --- |
| `SECRET_KEY` | Django secret key | Dev fallback |
| `DEBUG` | Enable debug mode (`True`/`False`) | `True` |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated allowed hosts | `127.0.0.1,localhost` |
| `CORS_ALLOWED_ORIGINS` | Comma-separated allowed CORS origins | Localhost origins in debug mode |
| `DATABASE_URL` | Hosted database connection URL; when set, selects PostgreSQL | Empty (uses SQLite) |
| `SQLITE_PATH` | Local SQLite database file path; used when `DATABASE_URL` is not set | `db.sqlite3` |
| `EVAL_ADMIN_USERNAME` | Required by `seed_demo`: local admin username | None |
| `EVAL_ADMIN_PASSWORD` | Required by `seed_demo`: local admin password | None |
| `EVAL_AUDITOR_USERNAME` | Required by `seed_demo`: local auditor username | None |
| `EVAL_AUDITOR_PASSWORD` | Required by `seed_demo`: local auditor password | None |
| `EVAL_TECHNICIAN_USERNAME` | Required by `seed_demo`: local technician username | None |
| `EVAL_TECHNICIAN_PASSWORD` | Required by `seed_demo`: local technician password | None |

## Management Commands

- `python manage.py seed_demo`: Idempotently creates the 25 grid locations (`A1`–`E5`), shuttle `SH-001`, demo users (reading `EVAL_*` variables), 7-day occupancy history, and sample pallets (when no pallets exist yet).
- `python manage.py create_occupancy_snapshot`: Records today's `OccupancySnapshot` from live pallet counts.

## API Endpoints

| Endpoint | Method | Auth | Description |
| --- | --- | --- | --- |
| `/api/health/` | GET | No | Health check |
| `/api/auth/login/` | POST | No | Login (returns token + user) |
| `/api/auth/logout/` | POST | Yes | Logout (deletes token) |
| `/api/auth/me/` | GET | Yes | Current user info |
| `/api/users/` | GET/POST | Admin | List/create users |
| `/api/users/<id>/` | GET/PUT/PATCH/DELETE | Admin | User detail/update/delete |
| `/api/users/<id>/set-password/` | POST | Admin | Set user password |
| `/api/users/<id>/reset-password/` | POST | Admin | Alias for set-password |
| `/api/warehouse/locations/` | GET | Yes | Warehouse grid with occupancy |
| `/api/warehouse/map/` | GET | Yes | Alias for warehouse grid |
| `/api/warehouse/load/` | POST | Tech/Admin | Load a pallet |
| `/api/warehouse/pallets/load/` | POST | Tech/Admin | Alias for load |
| `/api/warehouse/unload/` | POST | Tech/Admin | Unload a pallet |
| `/api/warehouse/pallets/unload/` | POST | Tech/Admin | Alias for unload |
| `/api/warehouse/pallets/<location>/` | GET | Yes | Pallet details at location |
| `/api/warehouse/shuttle/` | GET | Yes | Shuttle status |
| `/api/warehouse/dashboard/` | GET | Auditor/Admin | Dashboard stats & 7-day history |

## Deployment Notes

The hosted Render API uses PostgreSQL through `DATABASE_URL`; local evaluation uses SQLite and honours `SQLITE_PATH`. The deployed API is at https://warehouse-api-ocr0.onrender.com/. For deployment, set `DEBUG=False`, configure `SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, and set `CORS_ALLOWED_ORIGINS` to `https://warehouse-ui-dhu5.onrender.com`. Keep all credentials and database URLs in the service environment, never in the repository.
