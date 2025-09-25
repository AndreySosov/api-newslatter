import pytest

from src.infrastructure.config.config_storage import Config


@pytest.fixture
def config() -> Config:
    return Config(
        db_dsn="postgresql+asyncpg://user:password@test-postgres:5432/newsletter_backend_test",
        rabbitmq="amqp://guest:guest@test-rabbit:5672/",
        redis="redis://test-redis:6379/0",
        test=True,
        mail_username="test_user@example.com",
        mail_password="supersecret",
        mail_port=587,
        mail_server="smtp.testmail.local",
        mysql_uri="mysql+aiomysql://user:password@test-mysql:3306/test_db",
    )
