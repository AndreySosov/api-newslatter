from fastapi.responses import JSONResponse
from starlette.requests import Request
import sentry_sdk


async def server_error_middleware(request: Request, call_next):
    try:
        response = await call_next(request)
        return response
    except Exception as e:
        sentry_sdk.capture_exception(e)
        return JSONResponse(
            {"detail": "Server error"},
            status_code=500
        )
