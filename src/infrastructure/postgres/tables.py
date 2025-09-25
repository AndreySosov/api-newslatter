from sqlalchemy import (
    Column,
    Integer,
    MetaData,
    String,
    Table,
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
        "liable_manager_name",
        String,
        nullable=False,
    ),
    Column(
        "liable_manager_email",
        String,
        nullable=False,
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
