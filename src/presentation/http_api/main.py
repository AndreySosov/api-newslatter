from dishka import make_async_container
from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import ORJSONResponse
from prometheus_fastapi_instrumentator import Instrumentator

from src.infrastructure.config.config_loader import load_forward_from_dotenv_file
from src.infrastructure.config.config_storage import Config
from src.infrastructure.ioc_container import InteractorProvider, LoggerProvider, RedisProvider, SessionProvider
from src.infrastructure.observability.tracing import setup_tracing
from src.presentation.http_api.endpoints import health_router, router

import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration
from src.presentation.http_api.middleware import server_error_middleware


def create_app() -> FastAPI:
    app = FastAPI(
        title="News letter api",
        docs_url="/docs",
        openapi_url="/api/openapi/",
        default_response_class=ORJSONResponse,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(router)
    app.include_router(health_router)

    Instrumentator().instrument(app).expose(app, endpoint="/metrics")

    return app


def app_factory() -> FastAPI:
    config = load_forward_from_dotenv_file()

    app = create_app()

    sentry_sdk.init(
        dsn=config.glitchtip,
        integrations=[FastApiIntegration()],
        environment="production",
    )

    app.middleware("http")(server_error_middleware)

    container = make_async_container(
        LoggerProvider(),
        SessionProvider(),
        RedisProvider(),
        InteractorProvider(),
        context={Config: config},
    )

    setup_dishka(container=container, app=app)
    setup_tracing(app, config=config, service_name="newsletter_api")

    return app
