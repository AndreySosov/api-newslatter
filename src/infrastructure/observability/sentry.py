import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration

from src.infrastructure.config.config_storage import Config


def sentry_init(config: Config) -> None:
    sentry_sdk.init(
        dsn=config.glitchtip_dsn,
        integrations=[FastApiIntegration()],
        environment="production",
        traces_sample_rate=1.0,
        add_full_stack=True,
        enable_db_query_source=False,
        max_stack_frames=100
    )
