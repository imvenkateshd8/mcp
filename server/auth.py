"""API Key authentication middleware for the MCP server."""

import os
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse


class APIKeyAuthMiddleware(BaseHTTPMiddleware):
    """Middleware that validates API key from the Authorization header or query parameter."""

    # Paths that don't require authentication
    EXCLUDED_PATHS = {"/health", "/"}

    async def dispatch(self, request: Request, call_next):
        # Skip auth for health check and root
        if request.url.path in self.EXCLUDED_PATHS:
            return await call_next(request)

        api_key = os.environ.get("MCP_API_KEY", "")

        if not api_key:
            # If no API key is configured, allow all requests (dev mode)
            return await call_next(request)

        # Check Authorization header: "Bearer <key>"
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            token = auth_header[7:]
            if token == api_key:
                return await call_next(request)

        # Check query parameter: ?api_key=<key>
        query_key = request.query_params.get("api_key", "")
        if query_key == api_key:
            return await call_next(request)

        return JSONResponse(
            status_code=401,
            content={"error": "Unauthorized. Provide a valid API key via 'Authorization: Bearer <key>' header."},
        )
