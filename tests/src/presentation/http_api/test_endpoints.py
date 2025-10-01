import random
from dataclasses import asdict
from unittest.mock import patch

import pytest
from sqlalchemy import insert, select

from src.application.dto.regular_letter import CreateLetterDTO
from src.infrastructure.postgres.tables import letters
from src.presentation.taskiq_api.tasks import execute_regular_task


@pytest.fixture
def letter_payload():
    payload = CreateLetterDTO(
        client_id=random.randint(1, 100),
        email="email",
        liable_manager_name="liable_manager_name",
        liable_manager_email="liable_manager_email",
        time_interval="3w",
        enabled=1
    )
    return asdict(payload)


@pytest.mark.asyncio
async def test_add_new_letter_to_cron(letter_payload, client, session, logger):
    response = await client.post("/api/newsletter/", json=letter_payload)
    assert response.status_code == 200, response.content
    assert response.json()["status"] == "done"
    assert response.json()["msg"] == "created_successfully"

    rows = await session.execute(
        select(letters).where(letters.c.email == letter_payload["email"])
    )
    result = rows.mappings().one()
    assert result is not None
    assert result.time_interval == letter_payload["time_interval"]


@pytest.mark.asyncio
async def test_add_new_letter_to_cron_smth_went_wrong(letter_payload, client):
    with patch(
            "src.presentation.http_api.endpoints.CreateRegularLetterInteractor.__call__",
    ) as mocked_call:
        mocked_call.side_effect = Exception("something went wrong")

        response = await client.post("/api/newsletter/", json=letter_payload)

        assert response.status_code == 400
        data = response.json()
        assert data["detail"] == "Server error"


@pytest.mark.asyncio
async def test_list_all_scheduled_letters(client, logger, insert_several_letters):
    response = await client.get("/api/newsletter/all/")

    assert response.status_code == 200, response.content

    response = response.json()

    assert isinstance(response, list)
    assert len(response) == insert_several_letters


@pytest.mark.asyncio
async def test_list_all_scheduled_letters_empty_list(client):
    response = await client.get("/api/newsletter/all/")

    assert response.status_code == 200, response.content

    response = response.json()

    assert isinstance(response, list)
    assert response == []


@pytest.mark.asyncio
async def test_get_letter_by_client_id(client, insert_several_letters, session):
    rows = await session.execute(select(letters))
    first_one = rows.mappings().first()
    client_id = first_one.client_id

    response = await client.get(f"/api/newsletter/{client_id}/")
    assert response.status_code == 200, response.content

    expected = {
        "client_id": first_one.client_id,
        "email": first_one.email,
        "liable_manager_name": first_one.liable_manager_name,
        "liable_manager_email": first_one.liable_manager_email,
        "time_interval": first_one.time_interval,
        "task_id": first_one.task_id,
        "enabled": first_one.enabled,
    }
    assert expected == response.json()


@pytest.mark.asyncio
async def test_get_letter_by_client_id_fake_client_id(client):
    response = await client.get("/api/newsletter/12/")
    assert response.status_code == 404
    assert response.json()["detail"] == "does not exist"


@pytest.mark.asyncio
async def test_remove_from_scheduling(client, session, redis_source):
    task = await execute_regular_task.schedule_by_cron(
        source=redis_source, cron="* * * * *",
    )
    email = "fake email"
    client_id = random.randint(1, 100)
    await session.execute(
        insert(letters).values(
            client_id=client_id,
            email=email,
            liable_manager_name="liable_manager_name",
            liable_manager_email="liable_manager_name",
            time_interval="time",
            task_id=task.schedule_id,
            enabled=1
        )
    )
    await session.commit()

    response = await client.delete(f"/api/newsletter/{client_id}/")
    assert response.status_code == 200, response.content


@pytest.mark.asyncio
async def test_remove_from_scheduling_client_id_does_not_exist(client):
    response = await client.delete("/api/newsletter/12/")
    assert response.status_code == 400, response.content
    assert response.json()["detail"] == "does not exist"


@pytest.mark.asyncio
async def test_remove_from_scheduling_smth_went_wrong(client):
    with patch(
            "src.presentation.http_api.endpoints.RemoveFromSchedulingInteractor.__call__",
    ) as mocked_call:
        mocked_call.side_effect = Exception("something went wrong")

        response = await client.delete("/api/newsletter/12/")

        assert response.status_code == 400
        data = response.json()
        assert data["detail"] == "Server error"


@pytest.mark.asyncio
async def test_health_check(client):
    response = await client.get("/health/")
    assert response.status_code == 200, response.content
