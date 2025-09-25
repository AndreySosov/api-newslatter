import pytest
from unittest.mock import AsyncMock, patch

from src.presentation.taskiq_api.tasks import execute_regular_task


@pytest.mark.asyncio
async def test_execute_regular_task_calls_interactor(monkeypatch):
    mock_interactor = AsyncMock()
    mock_interactor.return_value = None

    with patch(
            "src.presentation.taskiq_api.tasks.SendLetterInteractor",
            return_value=mock_interactor,
    ):
        await execute_regular_task(
            client_email="client@example.com",
            liable_manager_name="Manager",
            liable_manager_email="manager@example.com",
        )

    mock_interactor.assert_awaited_once()
