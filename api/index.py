from src.main import app  # noqa: F401 — Vercel looks for `app`
from fastapi import Request

@app.get("/_debug")
async def debug(request: Request):
    return {"path": request.url.path, "scope_path": request.scope.get("path"), "root_path": request.scope.get("root_path")}
