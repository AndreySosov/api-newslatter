from taskiq import TaskiqEvents, TaskiqScheduler, TaskiqState, InMemoryBroker
from taskiq.schedule_sources import LabelScheduleSource
from taskiq_aio_pika import AioPikaBroker
from taskiq_redis import ListRedisScheduleSource

from src.infrastructure.config.config_loader import load_forward_from_dotenv_file

config = load_forward_from_dotenv_file()
broker = InMemoryBroker(await_inplace=True) if config.test else AioPikaBroker(config.rabbitmq)

redis_source = ListRedisScheduleSource(config.redis)
scheduler = TaskiqScheduler(
    broker=broker,
    sources=[LabelScheduleSource(broker), redis_source],
)


@broker.on_event(TaskiqEvents.WORKER_STARTUP)
async def startup(state: TaskiqState) -> None:  # noqa:ARG001
    await redis_source.startup()
