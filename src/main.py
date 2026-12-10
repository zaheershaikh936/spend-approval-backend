from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from src.core.config import settings
from src.core.database import SessionLocal

# Register all models with Base before create_all
import src.users.models  # noqa: F401
import src.requests.models  # noqa: F401
import src.notifications.models  # noqa: F401
import src.templates.models  # noqa: F401
import src.recurring.models  # noqa: F401

from src.auth.router import router as auth_router
from src.requests.router import router as requests_router
from src.approvals.router import router as approvals_router
from src.finance.router import router as finance_router
from src.config.router import router as config_router
from src.dashboard.router import router as dashboard_router
from src.notifications.router import router as notifications_router
from src.templates.router import router as templates_router
from src.recurring.router import router as recurring_router, internal_router as recurring_internal_router
from src.ai.router import router as ai_router

app = FastAPI(title="Orvane Spend Approval API", version="1.0.0")

# CORS — specific origin with credentials, or wildcard without
_wildcard = settings.FRONTEND_ORIGIN in ("*", "")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if _wildcard else [settings.FRONTEND_ORIGIN],
    allow_credentials=not _wildcard,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(requests_router)
app.include_router(approvals_router)
app.include_router(finance_router)
app.include_router(config_router)
app.include_router(dashboard_router)
app.include_router(notifications_router)
app.include_router(templates_router)
app.include_router(recurring_router)
app.include_router(recurring_internal_router)
app.include_router(ai_router)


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
