from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from src.core.config import settings
from src.core.database import Base, SessionLocal, engine

# Register all models with Base before create_all
import src.users.models  # noqa: F401
import src.requests.models  # noqa: F401

from src.auth.router import router as auth_router
from src.requests.router import router as requests_router
from src.approvals.router import router as approvals_router
from src.finance.router import router as finance_router
from src.config.router import router as config_router
from src.dashboard.router import router as dashboard_router

Base.metadata.create_all(bind=engine)

# Auto-seed on first deploy (no-op if data already exists)
def _auto_seed() -> None:
    from src.users.models import User
    with SessionLocal() as db:
        if db.query(User).count() == 0:
            from src.core.seed import run
            run()

_auto_seed()

app = FastAPI(title="Orvane Spend Approval API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_ORIGIN],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(requests_router)
app.include_router(approvals_router)
app.include_router(finance_router)
app.include_router(config_router)
app.include_router(dashboard_router)


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/ready", tags=["health"])
def ready() -> dict[str, str]:
    try:
        with SessionLocal() as db:
            db.execute(text("SELECT 1"))
        return {"status": "ready"}
    except Exception:
        from fastapi import Response
        return Response(status_code=503, content='{"status":"unavailable"}')
