"""
Rate limiting middleware. 

Simple sliding window counter per client IP 
Limits requests to /api/chat to RATE_LIMIT_RPM per minute 

For production, can replace in-memory dict with Redis to support multiple workers
"""

import time 
from collections import defaultdict

from fastapi import Request, HTTPException 
from starlette.middleware.base import BaseHTTPMiddleware

from app.config import settings

class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Initialize with an in-memory request tracker per clien IP
    """
    def __init__(self, app):
        super().__init__(app)
        # {ip: [timestamp, timestamp, ...]}
        self._requests: dict[str, list[float]] = defaultdict(list)

    async def dispatch(self, request: Request, call_next): 
        """
        Check rate limit before processing the request. 

        Only applies to /api/chat. Tracks the timestamp per IP in a sliding 60-secs window. 
        Returns 429 if the client exceeds RATE_LIMIT_RPM within the window
        """

        if request.url.path != "/api/chat":
            return await call_next(request)
        
        client_ip = request.client.host if request.client else "unknown"
        print("ddd", client_ip)
        now = time.time()
        window = 60.0

        # Clean old timestamp
        self._requests[client_ip] = [ 
            t for t in self._requests[client_ip] if now - t < window
        ]

        if len(self._requests[client_ip]) >= settings.RATE_LIMIT_PRM: 
            raise HTTPException(
                status_code=429, 
                detail=f"Rate limit exceeds. Max {settings.RATE_LIMIT_PRM} requests per minute"
            )
        
        self._requests[client_ip].append(now)
        return await call_next(request)
