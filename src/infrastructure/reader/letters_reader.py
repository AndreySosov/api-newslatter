from typing import TypedDict

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.exceptions import ErrorMessage, ObjDoesNotExistsError
from src.infrastructure.postgres.tables import letters


class Letter(TypedDict):
    client_id: int
    email: str
    liable_manager_name: str | None
    liable_manager_email: str | None
    time_interval: str
    task_id: str
    enabled: int


class LettersReader:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_all_letters(self) -> list[Letter]:
        stmt = select(
            func.json_build_object(
                "client_id", letters.c.client_id,
                "email", letters.c.email,
                "liable_manager_name", letters.c.liable_manager_name,
                "liable_manager_email", letters.c.liable_manager_email,
                "time_interval", letters.c.time_interval,
                "task_id", letters.c.task_id,
                "enabled", letters.c.enabled,
            )
        ).select_from(letters)

        result = await self.session.execute(stmt)
        return result.scalars().all()  # type: ignore[return-value]

    async def get_letter_by_client_id(self, *, client_id: int) -> Letter:
        stmt = select(
            func.json_build_object(
                "client_id", letters.c.client_id,
                "email", letters.c.email,
                "liable_manager_name", letters.c.liable_manager_name,
                "liable_manager_email", letters.c.liable_manager_email,
                "time_interval", letters.c.time_interval,
                "task_id", letters.c.task_id,
                "enabled", letters.c.enabled,
            )
        ).select_from(letters).where(letters.c.client_id == client_id)

        result = await self.session.execute(stmt)
        result = result.scalars().first()  # type: ignore[assignment]

        if result is None:
            raise ObjDoesNotExistsError(ErrorMessage.obj_does_not_exist.format(client_id=client_id))

        return result  # type: ignore[return-value]
