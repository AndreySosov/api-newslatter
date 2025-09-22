from dishka import Provider, Scope, provide
from src.application.interactors.create_regular_letter_interactor import CreateRegularLetterInteractor
import structlog
from src.infrastructure.postgres.transaction_manager import TransactionManager
from src.infrastructure.postgres.letter_mapper import LettersMapper


class InteractorProvider(Provider):
    @provide(scope=Scope.REQUEST)
    async def create_regular_letter_interactor(
            self,
            logger: structlog.BoundLogger,
            transaction_manager: TransactionManager,
            letters_mapper: LettersMapper
    ) -> CreateRegularLetterInteractor:
        return CreateRegularLetterInteractor(
            logger=logger,
            transaction_manager=transaction_manager,
            letters_mapper=letters_mapper
        )
