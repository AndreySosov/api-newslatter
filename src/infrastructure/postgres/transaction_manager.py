from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Self

import structlog
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.exceptions import TransactionError


class TransactionManager:
    def __init__(self, session: AsyncSession, logger: structlog.BoundLogger):
        self.session = session
        self.logger = logger

    @asynccontextmanager
    async def transaction_context(self) -> AsyncIterator[Self]:
        try:
            async with self.session.begin():
                yield self
        except TransactionError:
            self.logger.exception("Transaction error")
            raise
