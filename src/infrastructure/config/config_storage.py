from dataclasses import dataclass


@dataclass(slots=True, frozen=True)
class Config:
    db_dsn: str
    rabbitmq: str
    redis: str
    test: bool
