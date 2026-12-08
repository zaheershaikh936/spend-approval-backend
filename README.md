# Orvane Spend Approval — Backend

FastAPI backend for the Orvane internal spend approval system.

## Tech stack

- **Framework**: FastAPI
- **ORM**: SQLAlchemy 2 (async-ready)
- **Database**: SQLite (dev) — swap `DATABASE_URL` for PostgreSQL in production
- **Migrations**: Alembic
- **Auth**: JWT (`PyJWT`) + bcrypt (`passlib`)
- **Validation**: Pydantic v2 + pydantic-settings

## Prerequisites

- Python 3.11 or later
- `pip` or `pip-tools`

## Installation

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows

# 2. Install dependencies
pip install -r requirements.txt
```

## Environment variables

Create a `.env` file at the project root (see `.env.example`):

```env
DATABASE_URL=sqlite:///./spend_approval.db
SECRET_KEY=change-this-to-a-random-secret
FRONTEND_ORIGIN=http://localhost:3000
TOKEN_EXPIRE_HOURS=24
```

## Seed the database

Populate demo users, categories, projects, and trips:

```bash
python seed.py
```

## Running the server

```bash
uvicorn src.main:app --reload
```

The API will be available at [http://localhost:8000](http://localhost:8000).  
Interactive docs: [http://localhost:8000/docs](http://localhost:8000/docs)

## Demo accounts

| Role      | Email                       | Password   |
|-----------|-----------------------------|------------|
| Employee  | employee@orvane.example     | password   |
| Manager   | manager@orvane.example      | password   |
| Approver  | nadia@orvane.example        | password   |
| Finance   | finance@orvane.example      | password   |

## Project structure

```
src/
├── auth/                   # Authentication endpoints & JWT dependencies
│   ├── router.py           # POST /auth/login
│   ├── schemas.py          # LoginRequest, TokenResponse
│   ├── service.py          # authenticate()
│   └── dependencies.py     # get_current_user, require_role
├── users/
│   └── models.py           # User ORM model
├── requests/               # Spend request lifecycle
│   ├── router.py           # GET/POST /requests
│   ├── schemas.py
│   ├── models.py           # SpendRequest, Category, Project, Trip
│   └── service.py
├── approvals/              # Manager inbox & approve/reject
│   ├── router.py           # GET /inbox, POST /requests/{id}/approve|reject
│   ├── schemas.py
│   └── service.py
├── finance/                # Finance team view & payment marking
│   ├── router.py           # GET /finance/requests, POST /requests/{id}/pay
│   ├── schemas.py
│   └── service.py
├── config/                 # Form configuration (categories, currencies)
│   ├── router.py           # GET /config/request-form
│   └── schemas.py
├── dashboard/              # Dashboard aggregations
│   ├── router.py           # GET /dashboard
│   ├── schemas.py
│   └── service.py
├── core/                   # Cross-cutting concerns
│   ├── config.py           # Pydantic BaseSettings
│   ├── database.py         # SQLAlchemy engine & session
│   └── security.py         # JWT helpers, password hashing
└── main.py                 # FastAPI app init & router registration
tests/
├── conftest.py             # Pytest fixtures (test client, in-memory DB)
├── auth/
└── users/
seed.py                     # Demo data seeder
```

## Running tests

```bash
pytest
```

## Adding a migration (Alembic)

```bash
alembic revision --autogenerate -m "describe your change"
alembic upgrade head
```
