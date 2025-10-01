import structlog
from taskiq_redis import ListRedisScheduleSource

from src.infrastructure.postgres.letter_mapper import LettersMapper
from src.infrastructure.postgres.transaction_manager import TransactionManager


class RemoveFromSchedulingInteractor:
    def __init__(
            self,
            logger: structlog.BoundLogger,
            transaction_manager: TransactionManager,
            letters_mapper: LettersMapper,
            redis_source: ListRedisScheduleSource
    ):
        self.logger = logger
        self.transaction_manager = transaction_manager
        self.letters_mapper = letters_mapper
        self.redis_source = redis_source

    async def __call__(self, *, client_id: int) -> None:
        async with self.transaction_manager.transaction_context():
            letter = await self.letters_mapper.get_by_client_id(client_id=client_id)
            await self.redis_source.delete_schedule(letter.task_id)

            await self.letters_mapper.disable_regular_letter(client_id=client_id)
