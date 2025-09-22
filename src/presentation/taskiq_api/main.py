from taskiq import TaskiqEvents, TaskiqState
from taskiq_redis import ListRedisScheduleSource
from taskiq import TaskiqScheduler
from taskiq_aio_pika import AioPikaBroker

from src.infrastructure.config.config_loader import load_forward_from_dotenv_file
from taskiq.schedule_sources import LabelScheduleSource

config = load_forward_from_dotenv_file()
broker = AioPikaBroker(config.rabbitmq)

redis_source = ListRedisScheduleSource(config.redis)
scheduler = TaskiqScheduler(
    broker=broker,
    sources=[LabelScheduleSource(broker), redis_source],
)


@broker.on_event(TaskiqEvents.WORKER_STARTUP)
async def startup(state: TaskiqState) -> None:  # noqa:ARG001
    await redis_source.startup()
