import pandas as pd  # type: ignore [import-untyped]
import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from src.infrastructure.mysql_price_list import PriceList


@pytest.mark.asyncio
async def test_get_price_list_transforms_dataframe():
    fake_rows = [
        {
            "stock_name": "Основной ПК Горбушка",
            "product_id": "p1",
            "product_description_name": "CPU",
            "brand_name": "Intel",
            "product_partno": "i7-9700K",
            "product_name": "Intel Core i7",
            "product_barcodes": "123456",
            "product_count": 15,
            "price": 1000,
        },
        {
            "stock_name": "Основной МКС Добролюбова",
            "product_id": "p2",
            "product_description_name": "GPU",
            "brand_name": "NVIDIA",
            "product_partno": "RTX-3080",
            "product_name": "GeForce RTX 3080",
            "product_barcodes": "654321",
            "product_count": 3,
            "price": 2000,
        },
    ]

    mock_result = MagicMock()
    mock_result.mappings.return_value.all.return_value = fake_rows

    mock_conn = AsyncMock()
    mock_conn.execute.return_value = mock_result

    mock_engine = MagicMock()
    mock_engine.connect.return_value.__aenter__.return_value = mock_conn
    mock_engine.connect.return_value.__aexit__.return_value = False

    price_list = PriceList(mock_engine)

    df: pd.DataFrame = await price_list.get_price_list()

    assert isinstance(df, pd.DataFrame)
    assert set(df.columns) == {
        "Склад",
        "Артикул",
        "Тип",
        "Бренд",
        "Партномер",
        "Название",
        "Штрихкод",
        "Кол-во",
        "Цена",
    }

    assert df.loc[df["Артикул"] == "p1", "Кол-во"].iloc[0] == "**"
    assert df.loc[df["Артикул"] == "p2", "Кол-во"].iloc[0] == "*"

    mock_conn.execute.assert_called_once()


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
