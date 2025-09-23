from dishka import Provider, Scope, from_context, provide
from taskiq_redis import ListRedisScheduleSource

from src.infrastructure.config.config_storage import Config


class RedisProvider(Provider):
    context = from_context(provides=Config, scope=Scope.APP)

    @provide(scope=Scope.APP)
    def get_redis_schedule_source(self, config: Config) -> ListRedisScheduleSource:
        return ListRedisScheduleSource(config.redis)
