from dataclasses import dataclass


@dataclass(slots=True, frozen=True)
class Config:
    db_dsn: str
    rabbitmq: str
    redis: str
    test: bool
    mail_username: str
    mail_password: str
    mail_port: int
    mail_server: str
    mysql_uri: str
    otlp_endpoint: str
    glitchtip_dsn: str
    debug: bool
