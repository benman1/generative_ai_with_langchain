"""The fee server over streamable HTTP, behind a bearer-token check."""

import os

import uvicorn
from fee_server import mcp
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse


class BearerToken(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        expected = f"Bearer {os.environ['FEE_SERVER_TOKEN']}"
        if request.headers.get("authorization") != expected:
            return JSONResponse({"error": "unauthorized"}, status_code=401)
        return await call_next(request)


app = mcp.streamable_http_app()
app.add_middleware(BearerToken)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8100)
