from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Self

from sqlalchemy.ext.asyncio import AsyncSession


class TransactionManager:
    def __init__(self, session: AsyncSession):
        self.session = session

    @asynccontextmanager
    async def transaction_context(self) -> AsyncIterator[Self]:
        try:
            async with self.session.begin():
                yield self
        except Exception:
            raise
