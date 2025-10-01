import re

import structlog
from taskiq_redis import ListRedisScheduleSource

from src.application.dto.regular_letter import CreateLetterDTO
from src.domain.entities.regular_letter import RegularLetter
from src.infrastructure.exceptions import CronFormatError, ErrorMessage, ObjDoesNotExistsError
from src.infrastructure.postgres.letter_mapper import LettersMapper
from src.infrastructure.postgres.transaction_manager import TransactionManager
from src.presentation.taskiq_api.tasks import execute_regular_task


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

    async def __call__(self, data: CreateLetterDTO) -> RegularLetter:

        cron_schedule = self._parse_time_interval(data.time_interval)

        taskiq_task = await execute_regular_task.schedule_by_cron(
            source=self.redis_source,
            cron=cron_schedule,
            client_email=data.email,
            liable_manager_name=data.liable_manager_name,
            liable_manager_email=data.liable_manager_email
        )

        letter_entity = RegularLetter(
            client_id=data.client_id,
            email=data.email,
            liable_manager_name=data.liable_manager_name,
            liable_manager_email=data.liable_manager_email,
            time_interval=data.time_interval,
            task_id=str(taskiq_task.schedule_id),
            enabled=data.enabled,
        )

        async with self.transaction_manager.transaction_context():
            try:
                letter = await self.letters_mapper.get_by_client_id(client_id=data.client_id)
                await self.redis_source.delete_schedule(letter.task_id)
            except ObjDoesNotExistsError:
                pass

            await self.letters_mapper.create(data=letter_entity)

        return letter_entity

    @staticmethod
    def _parse_time_interval(time_interval: str) -> str:

        match = re.compile(r"^(\d+)([wdh])$").match(time_interval.strip())
        if not match:
            raise CronFormatError(ErrorMessage.wrong_cron_format.value)

        num = int(match.group(1))
        unit = match.group(2)

        match unit:
            case "h":
                return f"0 */{num} * * *"
            case "d":
                return f"0 0 */{num} * *"
            case "w":
                return f"0 0 */{num * 7} * *"
            case _:
                raise CronFormatError(ErrorMessage.wrong_cron_format.value)
