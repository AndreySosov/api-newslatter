import structlog

from src.application.dto.regular_letter import CreateLetterDTO
from src.domain.entities.regular_letter import RegularLetter
from src.infrastructure.postgres.letter_mapper import LettersMapper
from src.infrastructure.postgres.transaction_manager import TransactionManager
from src.presentation.taskiq_api.tasks import execute_regular_task

from taskiq_redis import ListRedisScheduleSource


class CreateRegularLetterInteractor:
    def __init__(
            self,
            *,
            logger: structlog.BoundLogger,
            transaction_manager: TransactionManager,
            letters_mapper: LettersMapper,
            redis_source: ListRedisScheduleSource
    ):
        self.logger = logger
        self.transaction_manager = transaction_manager
        self.letters_mapper = letters_mapper
        self.redis_source = redis_source

    async def __call__(self, data: CreateLetterDTO):
        taskiq_task = await execute_regular_task.schedule_by_cron(
            source=self.redis_source, cron="* * * * *",
        )

        letter_entity = RegularLetter(
            email=data.email,
            time_interval=data.time_interval,
            task_id=str(taskiq_task.schedule_id)
            # task_id=str(uuid.uuid4())
        )

        async with self.transaction_manager.transaction_context():
            await self.letters_mapper.create(data=letter_entity)

        return letter_entity
