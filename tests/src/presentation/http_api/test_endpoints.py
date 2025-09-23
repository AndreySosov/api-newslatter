from dataclasses import asdict

import pytest
from sqlalchemy import select, insert
from src.application.dto.regular_letter import CreateLetterDTO
from src.infrastructure.postgres.tables import letters
from unittest.mock import patch
from src.presentation.taskiq_api.tasks import execute_regular_task


@pytest.mark.asyncio
async def test_add_new_letter_to_cron(client, session, logger):
    payload = CreateLetterDTO(
        email="email",
        time_interval="time"
    )
    response = await client.post("/api/newsletter/", json=asdict(payload))
    assert response.status_code == 200, response.content
    assert response.json()["status"] == "done"
    assert response.json()["msg"] == "created_successfully"

    rows = await session.execute(
        select(letters).where(letters.c.email == payload.email)
    )
    result = rows.mappings().one()
    assert result is not None
    assert result.time_interval == payload.time_interval


@pytest.mark.asyncio
async def test_add_new_letter_to_cron_smth_went_wrong(client):
    with patch(
            "src.presentation.http_api.endpoints.CreateRegularLetterInteractor.__call__",
    ) as mocked_call:
        mocked_call.side_effect = Exception("something went wrong")
        payload = {
            "email": "test@example.com",
            "time_interval": "daily"
        }

        response = await client.post("/api/newsletter/", json=payload)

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
async def test_get_letter_by_email(client, insert_several_letters, session):
    rows = await session.execute(select(letters))
    first_one = rows.mappings().first()
    email = first_one.email

    response = await client.get(f"/api/newsletter/{email}/")
    assert response.status_code == 200, response.content

    expected = {
        "id": first_one.id,
        "email": first_one.email,
        "time_interval": first_one.time_interval,
        "task_id": first_one.task_id,
    }
    assert expected == response.json()


@pytest.mark.asyncio
async def test_get_letter_by_email_fake_email(client):
    response = await client.get("/api/newsletter/fake/")
    assert response.status_code == 400
    assert response.json()["detail"] == "does not exist"


@pytest.mark.asyncio
async def test_remove_from_scheduling(client, session, redis_source):
    task = await execute_regular_task.schedule_by_cron(
        source=redis_source, cron="* * * * *",
    )
    email = "fake email"
    await session.execute(
        insert(letters).values(
            email=email,
            time_interval="time",
            task_id=task.schedule_id
        )
    )
    await session.commit()

    response = await client.delete(f"/api/newsletter/{email}/")
    assert response.status_code == 200, response.content


@pytest.mark.asyncio
async def test_remove_from_scheduling_email_does_not_exist(client):
    response = await client.delete(f"/api/newsletter/some_email/")
    assert response.status_code == 400, response.content
    assert response.json()["detail"] == "does not exist"


@pytest.mark.asyncio
async def test_remove_from_scheduling_smth_went_wrong(client):
    with patch(
            "src.presentation.http_api.endpoints.RemoveFromSchedulingInteractor.__call__",
    ) as mocked_call:
        mocked_call.side_effect = Exception("something went wrong")

        response = await client.delete(f"/api/newsletter/some_email/")

        assert response.status_code == 400
        data = response.json()
        assert data["detail"] == "Server error"
