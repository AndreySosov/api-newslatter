import pytest
from sqlalchemy import MetaData


@pytest.mark.asyncio
async def test_letters_table_exists(engine, logger):
    metadata = MetaData()
    async with engine.begin() as conn:
        await conn.run_sync(metadata.reflect)

    letters_table = metadata.tables.get("letters")
    assert letters_table is not None

    expected_columns = {"client_id", "enabled", "email", "time_interval", "task_id", "liable_manager_name",
                        "liable_manager_email"}
    actual_columns = {col.name for col in letters_table.columns}

    assert expected_columns == actual_columns
