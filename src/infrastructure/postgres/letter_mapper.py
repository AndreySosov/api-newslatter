from sqlalchemy import insert
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.entities.regular_letter import RegularLetter
from src.infrastructure.postgres.tables import letters


class LettersMapper:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, *, data: RegularLetter) -> RegularLetter:
        await self.session.execute(
            insert(letters)
            .values(
                email=data.email,
                time_interval=data.time_interval,
                task_id=data.task_id,

            )
        )
        return data
