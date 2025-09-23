import random

import pytest
from src.application.dto.regular_letter import CreateLetterDTO
from dataclasses import asdict
from sqlalchemy import select, insert
from src.infrastructure.postgres.tables import letters
from faker import Faker

fake = Faker()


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
async def test_list_all_scheduled_letters(client, logger, session):
    fake_letters_amount = random.randint(1, 5)

    for _ in range(fake_letters_amount):
        await session.execute(
            insert(letters).values(
                email=fake.email(),
                time_interval=fake.word(),
                task_id=str(fake.uuid4())
            )
        )
    await session.commit()
    
    response = client.get("/api/newsletter/all/")

    assert response.status_code == 200, response.content

    response = response.json()

    assert isinstance(response, list)
    assert len(response) == fake_letters_amount
