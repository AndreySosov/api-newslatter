import pytest

from src.presentation.http_api.main import app_factory
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    app = app_factory()
    with TestClient(app) as test_client:
        yield test_client
