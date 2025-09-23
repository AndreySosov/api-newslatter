import structlog
from dishka import Provider, Scope, provide
from taskiq_redis import ListRedisScheduleSource

from src.application.interactors.create_regular_letter_interactor import CreateRegularLetterInteractor
from src.application.interactors.remove_from_scheduling_interactor import RemoveFromSchedulingInteractor
from src.infrastructure.postgres.letter_mapper import LettersMapper
from src.infrastructure.postgres.transaction_manager import TransactionManager


class InteractorProvider(Provider):
    @provide(scope=Scope.REQUEST)
    async def create_regular_letter_interactor(
            self,
            logger: structlog.BoundLogger,
            transaction_manager: TransactionManager,
            letters_mapper: LettersMapper,
            redis_source: ListRedisScheduleSource
    ) -> CreateRegularLetterInteractor:
        return CreateRegularLetterInteractor(
            logger=logger,
            transaction_manager=transaction_manager,
            letters_mapper=letters_mapper,
            redis_source=redis_source
        )

    @provide(scope=Scope.REQUEST)
    async def remove_from_scheduling_interactor(
            self,
            logger: structlog.BoundLogger,
            transaction_manager: TransactionManager,
            letters_mapper: LettersMapper,
            redis_source: ListRedisScheduleSource
    ) -> RemoveFromSchedulingInteractor:
        return RemoveFromSchedulingInteractor(
            transaction_manager=transaction_manager,
            logger=logger,
            redis_source=redis_source,
            letters_mapper=letters_mapper,
        )
