import pytest

from src.infrastructure.config.config_loader import load_forward_from_dotenv_file
from src.infrastructure.config.config_storage import Config


@pytest.fixture(scope="session")
def config(where_is_running, logger) -> Config:
    logger.info(where_is_running)
    if where_is_running == "docker":
        logger.info("сonfig for docker run")
        config = Config(
            db_dsn="postgresql+asyncpg://user:password@test-postgres:5432/newsletter_backend_test",
            rabbitmq="amqp://guest:guest@test-rabbit:5672/",
            redis="redis://test-redis:6379/0",
            test=True,
            mail_username="test_user@example.com",
            mail_password="supersecret",
            mail_port=587,
            mail_server="smtp.testmail.local",
            mysql_uri="mysql+aiomysql://crm:5Q2M07BKPP5rOfo4uQsE0ZRe6rE9VBvf@percona:3306/db_alikson_old/test_db",
            otlp_endpoint="https://example.com",
        )

    elif where_is_running == "ci_cd":
        logger.info("сonfig for ci cd run")
        config = load_forward_from_dotenv_file()
    else:
        logger.info("сonfig for local run")
        config = Config(
            db_dsn="postgresql+asyncpg://crm-opt:V66kuNlymLtz8pVZRuhiVD5lGVS7kRBn@crm-opt-dev.alikson-tech.ru:5432/tests",
            rabbitmq="amqp://guest:guest@localhost:5672/",
            redis="redis://localhost:6379/0",
            test=True,
            mail_username="test_user@example.com",
            mail_password="supersecret",
            mail_port=587,
            mail_server="smtp.testmail.local",
            mysql_uri="mysql+aiomysql://crm:5Q2M07BKPP5rOfo4uQsE0ZRe6rE9VBvf@percona:3306/db_alikson_old/test_db",
            otlp_endpoint="https://example.com",
        )
    logger.info(config)
    return config
