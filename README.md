# LinkLite

LinkLite is a responsive URL shortener with JWT authentication, Redis caching, PostgreSQL storage, and per-link click analytics.

## Features

- User registration and login with secure password hashes
- HTTP/HTTPS URL validation
- Random collision-safe Base62 short codes
- Optional custom link names used exactly as entered (URL-safe characters only)
- Per-user duplicate-link policy
- HTTP 302 redirects and 404/410 responses
- Dashboard pagination, copy, and delete actions
- Redirect click events and 30-day analytics chart
- Redis cache with PostgreSQL fallback
- Docker Compose local environment

## Project structure

```text
frontend/  React + Vite web application
backend/   FastAPI application, SQLAlchemy models, tests
docker-compose.yml
.env.example
```

## Run locally with Docker

1. Copy `.env.example` to `.env` and replace the development secret.
2. Run `docker compose up --build`.
3. Open `http://localhost:5173`.
4. API documentation is at `http://localhost:8000/docs`.

PostgreSQL is available on port `5432`, Redis on `6379`, and a named volume persists database data.

## Run locally without Docker

### Backend

```powershell
cd backend
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The default SQLite database is `linklite.db`. Set `DATABASE_URL` to a PostgreSQL URL for production-style local use.

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

The custom-link preview uses `VITE_PUBLIC_BASE_URL` (defaults to `http://localhost:8000` for local development). Set it to the public short-link host when deploying.

The production frontend uses the deployed Render API URL from `frontend/.env.production`. The backend allows this Vercel project's deployment URLs and localhost; add any other frontend origins to `CORS_ORIGINS` as a comma-separated list.

## Tests

```powershell
cd backend
pytest -q
```

The test suite covers registration/login, duplicate URLs, URL validation, authorization, redirects, click counts, and deletion.

## API

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/register` | Register |
| POST | `/api/auth/login` | Login |
| POST | `/api/shorten` | Create or retrieve a link |
| GET | `/api/urls` | List owned links |
| GET | `/api/urls?link_type=generated` | List automatically generated links |
| GET | `/api/urls?link_type=custom` | List custom-alias links |
| GET | `/api/urls/{url_id}` | Get an owned link |
| DELETE | `/api/urls/{url_id}` | Delete an owned link |
| GET | `/api/analytics/{url_id}` | Get analytics |
| GET | `/{short_code}` | Redirect |

Authorization is a bearer JWT: `Authorization: Bearer <token>`.

To choose a custom short link, include `custom_alias` in a `POST /api/shorten` request. Names must contain 1-32 letters, numbers, hyphens, or underscores. The alias is never altered or given an automatic suffix; an already-used alias returns HTTP 409.

The Links and Custom Link pages use the authenticated `link_type` filter. Omitting it returns both types, which the dashboard uses for its combined statistics.

## Configuration

Copy `.env.example`. Required values:

- `APP_SECRET_KEY`: strong random signing key
- `DATABASE_URL`: SQLAlchemy database URL
- `REDIS_URL`: Redis URL
- `PUBLIC_BASE_URL`: externally visible backend URL
- `ACCESS_TOKEN_EXPIRE_MINUTES`: JWT lifetime
- `CORS_ORIGINS`: comma-separated frontend origins

## Data and privacy policy

MVP redirects count every successful request, including automated requests. Raw IP addresses are not stored. Referer and a coarse user-agent category may be retained with each click. Deleting a link removes its click history under the current retention policy.

## Production notes

- Use HTTPS and a strong, private `APP_SECRET_KEY`.
- Use managed PostgreSQL and Redis.
- Run SQL migrations instead of relying only on startup table creation.
- Existing databases are upgraded at startup with a persisted link-type marker and a type-scoped destination uniqueness constraint. PostgreSQL deployments can also apply `backend/migrations/002_url_link_types.sql` before startup.
- Older records created before the type marker are classified from the generated-code format. A legacy custom alias that is exactly seven alphanumeric characters is indistinguishable from an automatically generated code and is classified as generated.
- Keep secrets out of source control.
