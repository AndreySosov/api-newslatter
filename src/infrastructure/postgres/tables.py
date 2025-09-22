from sqlalchemy import (
    MetaData,
    Table, Column, Integer, String,
)

metadata = MetaData()

letters = Table(
    "letters",
    metadata,
    Column(
        "id",
        Integer,
        primary_key=True,
        autoincrement=True
    ),
    Column(
        "email",
        String,
        nullable=False,
        index=True,
    ),
    Column(
        "time_interval",
        String,
        nullable=False,
    ),
    Column(
        "task_id",
        String,
        nullable=False,
    ),
)
