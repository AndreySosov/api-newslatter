from collections.abc import AsyncIterable

import structlog
from dishka import Provider, Scope, from_context, provide
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from src.infrastructure.config.config_storage import Config
from src.infrastructure.postgres.letter_mapper import LettersMapper
from src.infrastructure.postgres.transaction_manager import TransactionManager
from src.infrastructure.reader.letters_reader import LettersReader


class SessionProvider(Provider):
    context = from_context(provides=Config, scope=Scope.APP)

    @provide(scope=Scope.APP)
    async def engine(self, config: Config) -> AsyncIterable[AsyncEngine]:
        engine = create_async_engine(
            config.db_dsn,
            echo=False,
            pool_size=50,
            max_overflow=50,
            pool_timeout=30,
            pool_pre_ping=True,
        )
        yield engine
        await engine.dispose()

    @provide(scope=Scope.APP)
    async def session_poll(self, engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
        return async_sessionmaker(bind=engine, expire_on_commit=False)

    @provide(scope=Scope.REQUEST)
    async def get_session(
            self,
            session_poll: async_sessionmaker[AsyncSession]
    ) -> AsyncIterable[AsyncSession]:
        session = session_poll()
        yield session
        await session.close()

    @provide(scope=Scope.REQUEST)
    async def get_transaction_manager(self, session: AsyncSession, logger: structlog.BoundLogger) -> TransactionManager:
        return TransactionManager(session=session, logger=logger)

    @provide(scope=Scope.REQUEST)
    async def get_letters_mapper(self, session: AsyncSession) -> LettersMapper:
        return LettersMapper(session=session)

    @provide(scope=Scope.REQUEST)
    async def get_letters_reader(self, session: AsyncSession) -> LettersReader:
        return LettersReader(session=session)
