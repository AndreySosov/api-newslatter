from sqlalchemy.ext.asyncio import AsyncSession
from typing import TypedDict
from sqlalchemy import func, select
from src.infrastructure.postgres.tables import letters


class Letters(TypedDict):
    id: int
    email: str
    time_interval: str
    task_id: str


class LettersReader:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_all_letters(self) -> list[Letters]:
        stmt = select(
            func.json_build_object(
                "id", letters.c.id,
                "email", letters.c.email,
                "time_interval", letters.c.time_interval,
                "task_id", letters.c.task_id,
            )
        ).select_from(letters)

        result = await self.session.execute(stmt)
        return result.scalars().all()
