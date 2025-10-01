from sqlalchemy import delete, select, update
from sqlalchemy.dialects.postgresql import insert

from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.entities.regular_letter import RegularLetter
from src.infrastructure.exceptions import ErrorMessage, ObjDoesNotExistsError
from src.infrastructure.postgres.tables import letters


class LettersMapper:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, *, data: RegularLetter) -> RegularLetter:
        stmt = insert(letters).values(
            client_id=data.client_id,
            email=data.email,
            liable_manager_name=data.liable_manager_name,
            liable_manager_email=data.liable_manager_email,
            time_interval=data.time_interval,
            task_id=data.task_id,
            enabled=data.enabled,
        )
        stmt = stmt.on_conflict_do_update(
            index_elements=[letters.c.client_id],
            set_={
                "email": data.email,
                "liable_manager_name": data.liable_manager_name,
                "liable_manager_email": data.liable_manager_email,
                "time_interval": data.time_interval,
                "task_id": data.task_id,
                "enabled": data.enabled,
            },
        )
        await self.session.execute(stmt)
        return data

    async def get_by_client_id(self, *, client_id: int) -> RegularLetter:
        rows = await self.session.execute(select(letters).where(letters.c.client_id == client_id))
        result = rows.mappings().first()

        if result is None:
            raise ObjDoesNotExistsError(ErrorMessage.obj_does_not_exist.format(client_id=client_id))

        return RegularLetter(
            client_id=result.client_id,
            email=result.email,
            liable_manager_name=result.liable_manager_name,
            liable_manager_email=result.liable_manager_email,
            time_interval=result.time_interval,
            task_id=result.task_id,
            enabled=result.enabled
        )

    async def disable_regular_letter(self, *, client_id: int) -> None:
        result = await self.session.execute(
            update(letters).where(letters.c.client_id == client_id)
            .values(enabled=0)
        )
        if result.rowcount == 0:
            raise ObjDoesNotExistsError(ErrorMessage.obj_does_not_exist.format(client_id=client_id))
