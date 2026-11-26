import time
import logging
from fastapi import Request

logger = logging.getLogger("gamestats")
logging.basicConfig(level=logging.INFO)


async def log_requests(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    ms = (time.time() - start) * 1000
    logger.info(f"{request.method} {request.url.path} -> {response.status_code} ({ms:.1f} ms)")
    return response