from fastapi import FastAPI, Request
from starlette.responses import Response
from starlette.middleware.base import BaseHTTPMiddleware
import logging
import time
class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        start_time = time.time()
        try:
            response: Response = await call_next(request)
            process_time = time.time() - start_time
            logging.info(
                f"Request: {request.method} {request.url} - "
                f"Status: {response.status_code} - "
                f"Process Time: {process_time:.4f}s"
            )
            return response
        except Exception as e:
            process_time = time.time() - start_time
            logging.exception(
                f"Request: {request.method} {request.url} - "
                f"Process Time: {process_time:.4f}s - "
                f"Exception: {e}"
            )
            raise
