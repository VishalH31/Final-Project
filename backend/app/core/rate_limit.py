import time
from collections import defaultdict
from fastapi import HTTPException, Request, status

# In-memory token bucket rate limiter for local / standalone dev
rate_limit_store = defaultdict(list)
MAX_REQUESTS_PER_MINUTE = 5


def check_rate_limit(request: Request, device_hash: str = None):
    client_ip = request.client.host if request.client else "unknown"
    key = device_hash or client_ip
    now = time.time()

    # Clear requests older than 60s
    requests = [t for t in rate_limit_store[key] if now - t < 60]
    if len(requests) >= MAX_REQUESTS_PER_MINUTE:

        
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many verification requests. Please try again in a minute.",
        )

    requests.append(now)
    rate_limit_store[key] = requests
