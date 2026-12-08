# Aznaoure Art - Backend

**Your Story in a Piece of Jewelry.**

Python/FastAPI/PostgreSQL backend for Aznaoure Art, an Armenian heritage jewelry brand.  
Frontend repo: `aznaoure-frontend`

## Tech Stack

| Layer | Technology |
|---|---|
| Framework | FastAPI |
| ORM | SQLAlchemy 2.0 |
| Migrations | Alembic |
| Database | PostgreSQL |
| Auth | python-jose (JWT) + passlib/bcrypt (password hashing) + google-auth (Google OAuth) |
| Server | Uvicorn |
| Hosting | Render |

The frontend is a separate TypeScript/React app (see `aznaoure-frontend`).

## Getting Started

### Prerequisites

- Python 3.11+
- A local PostgreSQL database (create one and point `DATABASE_URL` at it)

### Installation

```bash
git clone https://github.com/innaaznauryan/aznaoure-backend.git
cd aznaoure-backend
python -m venv .venv

# macOS/Linux
source .venv/bin/activate

# Windows PowerShell
.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

### Environment Variables

Create an `.env` file in the project root, using the configs below as a reference:

```env
GMAIL_OAUTH_CLIENT_ID=your-gmail-oauth-client-id
GMAIL_OAUTH_CLIENT_SECRET=your-gmail-oauth-client-secret
GMAIL_OAUTH_REFRESH_TOKEN=your-gmail-oauth-refresh-token
GMAIL_SENDER_EMAIL=aznaoure@gmail.com
ORDER_EMAILS=stakeholder1@example.com,stakeholder2@example.com
ADMIN_EMAIL=admin@domain.com
ALGORITHM=HS256
ALLOWED_ORIGINS=http://localhost:8080
DATABASE_URL=postgresql://user:password@host:port/dbname
GOOGLE_CLIENT_ID=xxxx...apps.googleusercontent.com
GEMINI_API_KEY=your-gemini-api-key
SECRET_KEY=your-jwt-secret-key
```

`ORDER_EMAILS` is a comma-separated list. Each address receives an order notification after an order is successfully created.

Order confirmations, stakeholder notifications, and password-reset messages are sent through the Gmail API using OAuth credentials for `GMAIL_SENDER_EMAIL`. Keep the OAuth client secret and refresh token private.

To generate Gmail OAuth credentials locally:

1. Place a Google OAuth desktop-client file at `credentials.json` in the project root.
2. Run `python scripts/get_gmail_token.py`.
3. Complete the browser authorization flow.
4. Copy `client_id`, `client_secret`, and `refresh_token` from the generated `gmail_token.json` into `GMAIL_OAUTH_CLIENT_ID`, `GMAIL_OAUTH_CLIENT_SECRET`, and `GMAIL_OAUTH_REFRESH_TOKEN`.

`credentials.json` and `gmail_token.json` are ignored by Git and must not be deployed or committed.

### Run Locally

```bash
uvicorn app.main:app --reload --port 8000
```

Run this from the repo root, not from inside `app/`.  
Swagger docs are available at `http://localhost:8000/docs` locally.  
Database url is expected to be reachable at `DATABASE_URL`.

## Available Scripts / Commands

| Command | Description |
|---|---|
| `uvicorn app.main:app --reload --port 8000` | Start the dev server |
| `alembic revision --autogenerate -m "message"` | Generate a new migration |
| `alembic upgrade head` | Apply pending migrations |
| `alembic stamp --purge` | Reset Alembic version tracking (for orphaned revision issues) |

## Core Features

### Authentication
- Email/password, Google OAuth, password-reset, access-token, and refresh-token flows.
- Google accounts link to existing password accounts by email match.
- `hashed_password` is nullable to support Google-only accounts.
- Sign-in and signup return an access token and a refresh token. Send the access token as a bearer token; when it expires, post `{"refresh_token": "..."}` to `/api/auth/refresh` to get a new access token.
- Access tokens expire after 15 minutes and refresh tokens expire after 7 days; password-reset tokens expire after 15 minutes.
- JWT-based session handling is decoded via the shared `get_current_user` dependency.

### Semantic Search
- Authenticated product search uses Gemini embeddings and pgvector.
- Each user is limited to 5 semantic searches per day.
- Keyword search remains available as a fallback when embeddings, the API key, or pgvector search are unavailable.

### Authorization
- Protected routes require a valid JWT via `get_current_user`.
- Admin-only product mutations are gated by `get_current_admin`, which checks the authenticated user's email against the `ADMIN_EMAIL` env var.
- Orders, addresses, favorites, and cart items are scoped to the authenticated user through the JWT - never through query params.

### Database Schema
- Tables: `products`, `orders`, `order_items`, `users`, `addresses`, `favorites`, `cart_items`.

### API Routers
- `/api/auth` - signup, login, Google auth, refresh, and password reset
- `/api/users` - current-user profile
- `/api/products` - product listing, CRUD, and semantic/keyword search
- `/api/orders` - checkout, order history, details, and status updates
- `/api/addresses` - user address management
- `/api/favorites` - user favorites
- `/api/cart` - user cart items
- `/media` - served product media
- `/health` - deployment health check

## Database Migrations

Alembic manages all schema changes.

```bash
alembic revision --autogenerate -m "description"
alembic upgrade head
```

Production migrations are always run **manually**, never automatically.

## Deployment

Deployed on **Render** via `render.yaml`.

Configure `DATABASE_URL`, `SECRET_KEY`, and `ALLOWED_ORIGINS` in the Render service. Configure `GOOGLE_CLIENT_ID`, `GEMINI_API_KEY`, and the Gmail OAuth variables for the corresponding features. Run pending Alembic migrations manually before or after deployment, as required for the target branch.
