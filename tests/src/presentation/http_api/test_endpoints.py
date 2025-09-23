import random

import pytest
from src.application.dto.regular_letter import CreateLetterDTO
from dataclasses import asdict
from sqlalchemy import select, insert
from src.infrastructure.postgres.tables import letters


@pytest.mark.asyncio
async def test_add_new_letter_to_cron(client, session, logger):
    payload = CreateLetterDTO(
        email="email",
        time_interval="time"
    )
    response = client.post("/api/newsletter/", json=asdict(payload))

    assert response.status_code == 200, response.content
    assert response.json()["status"] == "done"

    rows = await session.execute(
        select(letters).where(letters.c.email == payload.email)
    )
    result = rows.mappings().one()
    assert result is not None
    assert result.time_interval == payload.time_interval


@pytest.mark.asyncio
async def test_list_all_scheduled_letters(client, logger, insert_several_letters):
    response = client.get("/api/newsletter/all/")

    assert response.status_code == 200, response.content

    response = response.json()

    assert isinstance(response, list)
    assert len(response) == insert_several_letters


@pytest.mark.asyncio
async def test_list_all_scheduled_letters_empty_list(clientgi):
    response = client.get("/api/newsletter/all/")

    assert response.status_code == 200, response.content

    response = response.json()

    assert isinstance(response, list)
    assert response == []
