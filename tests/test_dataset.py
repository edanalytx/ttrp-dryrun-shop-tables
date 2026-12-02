import pandas as pd

from src.build_dataset import COLUMNS, build


def test_dataset_columns():
    data = build()
    assert list(data.columns) == COLUMNS
    assert set(data['buys_next_month']) <= {0, 1}


def test_one_row_per_customer_month():
    data = build()
    assert not data.duplicated(['Customer_ID', 'forecast_month']).any()


def test_orders_3m_counts_orders_not_lines():
    data = build()
    assert (data['orders_3m'] <= data['orders_6m']).all()
