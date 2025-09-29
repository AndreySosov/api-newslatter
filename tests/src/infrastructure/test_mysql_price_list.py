import pandas as pd  # type: ignore [import-untyped]
import pytest
from unittest.mock import patch, MagicMock

from src.infrastructure.mysql_price_list import PriceList
from sqlalchemy import create_engine

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
@pytest.mark.parametrize(
    "count, expected",
    [
        (0, "*"),
        (5, "*"),
        (10, "**"),
        (50, "**"),
        (100, "***"),
        (9999999, "***"),
        (-1, ""),
    ],
)
def test_lurk_count(count, expected):
    assert PriceList.lurk_count(count) == expected


@patch("src.infrastructure.mysql_price_list.pd.read_sql")
def test_get_price_list_transforms_dataframe(mock_read_sql):
    fake_df = pd.DataFrame(
        [
            {
                "stock_name": "Основной ПК Горбушка",
                "product_id": 123,
                "product_description_name": "Ноутбук",
                "brand_name": "Lenovo",
                "product_partno": "ABC123",
                "product_name": "IdeaPad",
                "product_barcodes": "111222333",
                "product_count": 15,
                "price": 45000,
            }
        ]
    )
    mock_read_sql.return_value = fake_df

    fake_engine = MagicMock()
    fake_conn = MagicMock()
    fake_engine.connect.return_value.__enter__.return_value = fake_conn

    price_list = PriceList(engine=fake_engine)
    result_df = price_list.get_price_list()

    mock_read_sql.assert_called_once()
    _, kwargs = mock_read_sql.call_args
    assert "sql" in kwargs
    assert kwargs["con"] == fake_conn
    assert kwargs["columns"] == [
        "stock_name",
        "product_id",
        "product_description_name",
        "brand_name",
        "product_partno",
        "product_name",
        "product_barcodes",
        "product_count",
        "price",
    ]

    assert list(result_df.columns) == [
        "Склад",
        "Артикул",
        "Тип",
        "Бренд",
        "Партномер",
        "Название",
        "Штрихкод",
        "Кол-во",
        "Цена",
    ]
    assert result_df.loc[0, "Кол-во"] == "**"
    assert result_df.loc[0, "Цена"] == 45000


@pytest.mark.asyncio
async def test_get_price_list_real_case(config, logger):
    engine = create_async_engine(config.mysql_uri)
    interact = PriceList(engine=engine)
    result = await interact.get_price_list()
    logger.info(result)
