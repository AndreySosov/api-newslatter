import pytest
from src.infrastructure.config.config_storage import Config


@pytest.fixture
def config() -> Config:
    return Config(
        db_dsn="postgresql+asyncpg://user:password@test-postgres:5432/newsletter_backend_test",
        rabbitmq="amqp://guest:guest@rabbitmq:5672/",
        redis="redis://redis:6379/0",
        test=True,
    )
