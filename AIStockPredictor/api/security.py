
import time
import hmac

from collections import defaultdict, deque

from fastapi import Request, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from AIStockPredictor.api.usage import record_request


# Swagger HTTP Bearer authentication
security = HTTPBearer(
    scheme_name="API Key",
    description="Enter your API key"
)


# Demo API keys
API_KEYS = {
    "sk_demo_client_123456789": {
        "name": "Demo Client",
        "requests_per_minute": 5
    },
    "sk_demo_admin_987654321": {
        "name": "Admin Client",
        "requests_per_minute": 20
    }
}


# Request timestamps for each API key and endpoint
request_history = defaultdict(deque)


async def authenticate_request(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    api_key = credentials.credentials

    # Validate API key
    client = None

    for stored_key, key_data in API_KEYS.items():
        if hmac.compare_digest(api_key, stored_key):
            client = key_data
            break

    if client is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid API key"
        )

    # Identify endpoint
    route = request.scope.get("route")
    endpoint = route.path if route else request.url.path

    limiter_key = (api_key, request.method, endpoint)

    # Check rate limit
    now = time.monotonic()
    timestamps = request_history[limiter_key]

    # Remove requests older than 60 seconds
    while timestamps and now - timestamps[0] >= 60:
        timestamps.popleft()

    limit = client["requests_per_minute"]

    if len(timestamps) >= limit:
        retry_after = max(
            1,
            int(60 - (now - timestamps[0]))
        )

        raise HTTPException(
            status_code=429,
            detail=f"Rate limit exceeded. Maximum {limit} requests per minute.",
            headers={"Retry-After": str(retry_after)}
        )

    # Register accepted request
    timestamps.append(now)

    request.state.api_key = api_key
    request.state.client_name = client["name"]

    # Record API usage
    record_request(api_key)

    return api_key
