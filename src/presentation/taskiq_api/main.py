from taskiq import TaskiqEvents, TaskiqState
from taskiq_redis import ListRedisScheduleSource
from taskiq import InMemoryBroker, TaskiqScheduler
from taskiq_aio_pika import AioPikaBroker

from src.infrastructure.config.config_loader import load_forward_from_dotenv_file
from taskiq.schedule_sources import LabelScheduleSource
import structlog

logger = structlog.get_logger()
config = load_forward_from_dotenv_file()
logger.info(config)
# broker = InMemoryBroker(await_inplace=True) if config.test else AioPikaBroker(config.rabbitmq)
broker = AioPikaBroker(config.rabbitmq)

redis_source = ListRedisScheduleSource(config.redis)
scheduler = TaskiqScheduler(
    broker=broker,
    sources=[LabelScheduleSource(broker), redis_source],
)


@broker.on_event(TaskiqEvents.WORKER_STARTUP)
async def startup(state: TaskiqState) -> None:  # noqa:ARG001
    await redis_source.startup()
