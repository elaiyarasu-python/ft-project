# snf-tracking-api

SNF Workflow API for managing facilities and patient information.

## Stack

- FastAPI
- SQLAlchemy 2.x
- PostgreSQL
- Alembic
- JWT authentication
- Pytest

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
copy .env.example .env
```

Update `.env` with the PostgreSQL connection and a secure `JWT_SECRET_KEY`.

## Database

```powershell
alembic upgrade head
```

The first migration creates the `users` table used by JWT authentication.

## Run

```powershell
uvicorn app.main:app --reload
```

Health check:

```text
GET /health
```

Auth endpoints:

```text
POST /api/v1/auth/register
POST /api/v1/auth/login
POST /api/v1/auth/refresh
GET  /api/v1/auth/me
POST /api/v1/auth/logout
GET  /api/v1/users/me
```

## Security

The API includes:

- **Rate limiting** (SlowAPI) — default `120/minute` per IP; auth routes (`login`, `register`, `refresh`) limited to `10/minute`
- **Security headers** — `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, HSTS in production
- **Request body size limit** — default 1 MB
- **Trusted hosts** — enforced in production/staging
- **Tightened CORS** — explicit methods/headers only
- **Startup validation** — rejects default JWT secret or debug mode in production

Configure in `.env`:

```env
RATE_LIMIT_ENABLED=true
RATE_LIMIT_DEFAULT="120/minute"
RATE_LIMIT_AUTH="10/minute"
MAX_REQUEST_BODY_BYTES=1048576
TRUSTED_HOSTS=["your-api-domain.com"]
ENVIRONMENT=production
```

## Test and quality checks

Run all gates locally (Windows, macOS, or Linux — no bash required):

```powershell
python scripts/quality_check.py
```

This runs **Ruff**, **pytest**, and generates a **code-review-report.md** with automated findings.

Individual steps:

```powershell
ruff check app tests
pytest
python scripts/ci_code_review.py
```
