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
        "client_id",
        Integer,
        primary_key=True,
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
        nullable=True,
    ),
    Column(
        "liable_manager_email",
        String,
        nullable=True,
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
    Column(
        "enabled",
        Integer,
        nullable=False,
    ),

)
