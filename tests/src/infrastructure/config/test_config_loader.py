import pytest

from src.infrastructure.config.config_loader import load_forward_from_dotenv_file
from src.infrastructure.config.config_storage import Config


@pytest.mark.asyncio
async def test_load_forward_from_dotenv_file(monkeypatch, tmp_path, logger):
    monkeypatch.setenv("DATABASE_DSN", "db_url")
    monkeypatch.setenv("RABBITMQ_URL", "rabbit_url")
    monkeypatch.setenv("REDIS_URL", "redis_url")
    monkeypatch.setenv("TESTS", "true")

    config = load_forward_from_dotenv_file()

    assert isinstance(config, Config)
    assert config.db_dsn == "db_url"
    assert config.rabbitmq == "rabbit_url"
    assert config.redis == "redis_url"
    assert config.test is True
