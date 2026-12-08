import json

async def app(scope, receive, send):
    if scope["type"] != "http":
        return
    path = scope.get("path", "")
    root = scope.get("root_path", "")
    body = json.dumps({"path": path, "root_path": root}).encode()
    await send({"type": "http.response.start", "status": 200,
                "headers": [[b"content-type", b"application/json"]]})
    await send({"type": "http.response.body", "body": body})
