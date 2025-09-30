from sqlalchemy import delete, insert, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.entities.regular_letter import RegularLetter
from src.infrastructure.exceptions import ErrorMessage, ObjDoesNotExistsError
from src.infrastructure.postgres.tables import letters


class LettersMapper:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, *, data: RegularLetter) -> RegularLetter:
        """client_email: str, liable_manager_name: str, liable_manager_email: str"""
        await self.session.execute(
            insert(letters)
            .values(
                email=data.email,
                liable_manager_name=data.liable_manager_name,
                liable_manager_email=data.liable_manager_email,
                time_interval=data.time_interval,
                task_id=data.task_id,

            )
        )
        return data

    async def get_by_email(self, *, email: str) -> RegularLetter:
        rows = await self.session.execute(select(letters).where(letters.c.email == email))
        result = rows.mappings().first()

        if result is None:
            raise ObjDoesNotExistsError(ErrorMessage.obj_does_not_exist.format(email=email))

        return RegularLetter(
            email=result.email,
            liable_manager_name=result.liable_manager_name,
            liable_manager_email=result.liable_manager_email,
            time_interval=result.time_interval,
            task_id=result.task_id,
        )

    async def drop_by_email(self, *, email: str) -> None:
        await self.session.execute(delete(letters).where(letters.c.email == email))
