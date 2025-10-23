import os

from dotenv import load_dotenv

from src.infrastructure.config.config_storage import Config


def load_config_from_env() -> Config:
    return Config(
        db_dsn=os.environ["DATABASE_DSN"],
        rabbitmq=os.environ["RABBITMQ_URL"],
        redis=os.environ["REDIS_URL"],
        test=os.environ.get("TESTS") == "true",
        mail_username=os.environ["MAIL_USERNAME"],
        mail_password=os.environ["MAIL_PASSWORD"],
        mail_port=int(os.environ["MAIL_PORT"]),
        mail_server=os.environ["MAIL_SERVER"],
        mysql_uri=os.environ["MYSQL_URI"],
        otlp_endpoint=os.environ["OTLP_ENDPOINT"],
        glitchtip=os.environ["GLITCHTIP"],
        debug=bool(int(os.environ.get("DEBUG", "0"))),
    )


def load_forward_from_dotenv_file() -> Config:
    load_dotenv()
    return load_config_from_env()
