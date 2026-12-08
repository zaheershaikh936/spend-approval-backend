from fastapi import FastAPI, Request

app = FastAPI()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/{path:path}")
async def catch_all(path: str, request: Request):
    return {
        "received_path": f"/{path}",
        "url_path": request.url.path,
        "scope_path": request.scope.get("path"),
        "root_path": request.scope.get("root_path"),
    }
