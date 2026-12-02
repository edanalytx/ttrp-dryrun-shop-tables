"""One test per point, with small hand-made tables in a temporary folder."""
import json
import shutil
from pathlib import Path

import pandas as pd
import pytest

from src.build_dataset import COLUMNS, build
from src.load import BadInput

MONTHS = [f'2025-{m:02d}' for m in range(1, 13)]


def tables(tmp, orders, items, months=MONTHS):
    tmp.mkdir(parents=True, exist_ok=True)
    (tmp / 'customers.csv').write_text('Customer_ID,name,city\nC1,A,X\nC2,B,Y\n')
    (tmp / 'orders.csv').write_text('Order_ID,Customer_ID,Order_Date,Status\n' + ''.join(f'{o}\n' for o in orders))
    (tmp / 'order_items.csv').write_text('Order_ID,Product_ID,Quantity,Unit_Price_INR\n' + ''.join(f'{i}\n' for i in items))
    (tmp / 'coverage.json').write_text(json.dumps({'complete_months': months}))
    return tmp


def test_ac1_orders_not_lines_and_cancelled_ignored(tmp_path):
    raw = tables(tmp_path / 'raw', ['O1,C1,2025-05-02,FULFILLED', 'O2,C1,2025-06-03,FULFILLED', 'O3,C1,2025-06-04,CANCELLED'],
                 ['O1,P1,2,100', 'O1,P2,1,50', 'O2,P1,3,100', 'O3,P3,9,10'])
    row = build(raw, tmp_path / 'out').query("forecast_month == '2025-07'").iloc[0]
    assert row['orders_3m'] == 2 and row['units_3m'] == 6 and row['value_3m'] == 550.0


def test_ac2_shape(tmp_path):
    raw = tables(tmp_path / 'raw', ['O1,C1,2025-05-02,FULFILLED'], ['O1,P1,1,10'])
    data = build(raw, tmp_path / 'out')
    assert list(data.columns) == COLUMNS and set(data['buys_next_month']) <= {0, 1}
    assert not data.duplicated(['Customer_ID', 'forecast_month']).any()


def test_ac3_orders_inside_t_change_only_the_target(tmp_path):
    base_o, base_i = ['O1,C1,2025-05-02,FULFILLED'], ['O1,P1,1,10']
    a = build(tables(tmp_path / 'a', base_o, base_i), tmp_path / 'oa').query("forecast_month == '2025-07'")
    b = build(tables(tmp_path / 'b', base_o + ['O9,C1,2025-07-01,FULFILLED'], base_i + ['O9,P9,50,999']), tmp_path / 'ob').query("forecast_month == '2025-07'")
    feats = [c for c in COLUMNS if c not in ('Customer_ID', 'forecast_month', 'buys_next_month')]
    pd.testing.assert_frame_equal(a[feats].reset_index(drop=True), b[feats].reset_index(drop=True))
    assert a['buys_next_month'].tolist() == [0] and b['buys_next_month'].tolist() == [1]


def test_ac4_fewer_than_10_months_stops(tmp_path):
    raw = tables(tmp_path / 'raw', ['O1,C1,2025-05-02,FULFILLED'], ['O1,P1,1,10'], MONTHS[:9])
    with pytest.raises(BadInput, match='10 complete months'):
        build(raw, tmp_path / 'out')
    assert not (tmp_path / 'out').exists()


@pytest.mark.parametrize('orders,items,msg', [
    (['O1,C1,2025-05-02,FULFILLED', 'O1,C1,2025-05-03,FULFILLED'], ['O1,P1,1,10'], 'orders.csv row 3'),
    (['O1,C7,2025-05-02,FULFILLED'], ['O1,P1,1,10'], 'unknown Customer_ID'),
    (['O1,C1,2025-05-02,FULFILLED'], ['O1,P1,0,10'], 'order_items.csv row 2'),
])
def test_ac5_bad_rows_stop(tmp_path, orders, items, msg):
    raw = tables(tmp_path / 'raw', orders, items)
    before = (raw / 'orders.csv').read_text()
    with pytest.raises(BadInput, match=msg):
        build(raw, tmp_path / 'out')
    assert (raw / 'orders.csv').read_text() == before
