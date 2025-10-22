import sentry_sdk
from fastapi.responses import JSONResponse
from starlette.requests import Request


async def server_error_middleware(request: Request, call_next): # type: ignore
    try:
        return await call_next(request)
    except Exception as e: # noqa: BLE001
        sentry_sdk.capture_exception(e)
        return JSONResponse(
            {"detail": "Server error"},
            status_code=500
        )
