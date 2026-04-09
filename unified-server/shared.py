import os
from functools import wraps
from typing import Optional

from flask import request, jsonify, Response

API_KEY = None
ALLOWED_ORIGINS: list[str] = []

# When set, browser-facing HTML responses require matching HTTP Basic credentials.
HTML_BASIC_USER: Optional[str] = None
HTML_BASIC_PASSWORD: Optional[str] = None


def html_basic_auth_response() -> Response:
    return Response(
        "Unauthorized",
        401,
        {"WWW-Authenticate": 'Basic realm="HTML"' },
    )


def require_html_basic_or_skip() -> Optional[Response]:
    """If HTML Basic Auth is configured, return 401 Response when missing/invalid; else None."""
    if HTML_BASIC_USER is None or HTML_BASIC_PASSWORD is None:
        return None
    auth = request.authorization
    if not auth or auth.username != HTML_BASIC_USER or auth.password != HTML_BASIC_PASSWORD:
        return html_basic_auth_response()
    return None


def add_cors_headers(response):
    origin = request.headers.get("Origin", "")
    if origin and (origin in ALLOWED_ORIGINS or "*" in ALLOWED_ORIGINS):
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Access-Control-Allow-Headers"] = "Content-Type, X-API-Key, Authorization"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
        response.headers["Access-Control-Max-Age"] = "3600"
        response.headers["Access-Control-Expose-Headers"] = "Content-Disposition"
    return response

def require_api_key(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if request.method == "OPTIONS":
            return f(*args, **kwargs)
        if API_KEY is None:
            return f(*args, **kwargs)
        key = request.headers.get("X-API-Key") or request.args.get("api_key")
        if key != API_KEY:
            return jsonify({"error": "Unauthorized"}), 401
        return f(*args, **kwargs)
    return decorated
