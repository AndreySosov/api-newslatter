import os

from dotenv import load_dotenv

from src.infrastructure.config.config_storage import Config


def load_config_from_env() -> Config:
    return Config(
        db_dsn=os.environ["DATABASE_DSN"],
        rabbitmq=os.environ["RABBITMQ_URL"],
        redis=os.environ["REDIS_URL"],
        test=os.environ.get("TESTS") == "true",
    )


def load_forward_from_dotenv_file() -> Config:
    # if os.getenv("TESTS") == "true":
    #     load_dotenv(
    #         dotenv_path="tests/.env.test",
    #         override=True,
    #     )
    #
    # else:
    load_dotenv()
    return load_config_from_env()
