# Warehouse Management System API

A Django REST Framework API for managing a 5×5 grid warehouse with shuttle-based pallet transfer.

## Supported Runtime

- **Python**: 3.11+ (verified on Python 3.14)

## Local Setup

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
| `CORS_ALLOWED_ORIGINS` | Comma-separated allowed CORS origins | Empty |
| `SQLITE_PATH` | Path to SQLite database file | `db.sqlite3` |
| `EVAL_ADMIN_USERNAME` | Demo admin username for `seed_demo` | `demo_admin` |
| `EVAL_ADMIN_PASSWORD` | Demo admin password for `seed_demo` | Placeholder dev password |
| `EVAL_AUDITOR_USERNAME` | Demo auditor username for `seed_demo` | `demo_auditor` |
| `EVAL_AUDITOR_PASSWORD` | Demo auditor password for `seed_demo` | Placeholder dev password |
| `EVAL_TECHNICIAN_USERNAME` | Demo technician username for `seed_demo` | `demo_technician` |
| `EVAL_TECHNICIAN_PASSWORD` | Demo technician password for `seed_demo` | Placeholder dev password |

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

For hosted deployment (e.g., Render), use a persistent relational database (such as PostgreSQL) instead of an ephemeral SQLite file, set `DEBUG=False`, configure `SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, and `CORS_ALLOWED_ORIGINS` to your hosted UI origin.
