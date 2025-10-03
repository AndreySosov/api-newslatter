import pytest_asyncio
from asgi_lifespan import LifespanManager
from httpx import ASGITransport, AsyncClient
from dishka import make_async_container
from dishka.integrations.fastapi import setup_dishka
from src.presentation.http_api.main import create_app
from src.infrastructure.config.config_storage import Config
from src.infrastructure.ioc_container import SessionProvider, InteractorProvider, LoggerProvider, RedisProvider
from dishka import Provider, Scope, from_context, provide
from collections.abc import AsyncIterable
import structlog
from src.infrastructure.config.config_storage import Config
from src.infrastructure.postgres.letter_mapper import LettersMapper
from src.infrastructure.postgres.transaction_manager import TransactionManager
from src.infrastructure.reader.letters_reader import LettersReader

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
)


class TestSessionProvider(Provider):
    context = from_context(provides=Config, scope=Scope.APP)

    def __init__(self, engine: AsyncEngine, scope: Scope):
        super().__init__(scope)
        self.engine = engine

    @provide(scope=Scope.APP)
    async def session_poll(self) -> async_sessionmaker[AsyncSession]:
        return async_sessionmaker(bind=self.engine, expire_on_commit=False)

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


@pytest_asyncio.fixture
async def client(config, engine, logger):
    app = create_app()
    container = make_async_container(
        LoggerProvider(),
        TestSessionProvider(engine, scope=Scope.APP),
        RedisProvider(),
        InteractorProvider(),
        context={Config: config},
    )
    setup_dishka(container=container, app=app)

    async with LifespanManager(app), AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test",
    ) as client:
        yield client
