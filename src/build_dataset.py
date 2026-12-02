"""Build data/processed/customer_month.parquet from the shop tables (make data)."""
import json
import sys
from pathlib import Path

import pandas as pd

from src.load import BadInput, load_orders

RAW = Path('data/raw')
OUT = Path('data/processed')
COLUMNS = ['Customer_ID', 'forecast_month', 'orders_1m', 'orders_3m', 'orders_6m', 'units_3m', 'value_3m',
           'avg_order_value_3m', 'active_months_6m', 'days_since_last_order', 'distinct_products_3m',
           'month_of_year', 'buys_next_month']


def load_items(path=RAW / 'order_items.csv', orders=None):
    items = pd.read_csv(path, dtype={'Order_ID': str, 'Product_ID': str})
    bad = items['Quantity'] <= 0
    if bad.any():
        raise BadInput(f'order_items.csv row {int(bad.idxmax()) + 2}: Quantity must be more than 0')
    if orders is not None:
        unknown = ~items['Order_ID'].isin(orders['Order_ID'])
        if unknown.any():
            raise BadInput(f'order_items.csv row {int(unknown.idxmax()) + 2}: unknown Order_ID')
    return items


def build(raw=RAW, out=OUT):
    raw = Path(raw)
    orders = load_orders(raw / 'orders.csv')
    customers = pd.read_csv(raw / 'customers.csv', dtype=str)
    unknown = ~orders['Customer_ID'].isin(customers['Customer_ID'])
    if unknown.any():
        raise BadInput(f'orders.csv row {int(unknown.idxmax()) + 2}: unknown Customer_ID')
    items = load_items(raw / 'order_items.csv', orders)
    months = json.loads((raw / 'coverage.json').read_text())['complete_months']
    if len(months) < 10:
        raise BadInput('coverage.json: fewer than 10 complete months')

    items['value'] = items['Quantity'] * items['Unit_Price_INR']
    per_order = items.groupby('Order_ID').agg(units=('Quantity', 'sum'), value=('value', 'sum'),
                                              products=('Product_ID', lambda s: set(s))).reset_index()
    done = orders[orders['Status'] == 'FULFILLED'].merge(per_order, on='Order_ID')
    done['month'] = done['Order_Date'].dt.to_period('M')
    last_order = done.groupby('Customer_ID')['Order_Date'].max()

    rows = []
    for m in months[6:]:
        t = pd.Period(m, freq='M')
        start = t.to_timestamp()
        w6 = done[(done['month'] >= t - 6) & (done['month'] < t)]
        w3 = w6[w6['month'] >= t - 3]
        w1 = w6[w6['month'] >= t - 1]
        buyers = set(done.loc[done['month'] == t, 'Customer_ID'])
        for cid, g6 in w6.groupby('Customer_ID'):
            g3, g1 = w3[w3['Customer_ID'] == cid], w1[w1['Customer_ID'] == cid]
            v3 = float(g3['value'].sum())
            rows.append({'Customer_ID': cid, 'forecast_month': m, 'orders_1m': len(g1), 'orders_3m': len(g3),
                         'orders_6m': len(g6), 'units_3m': int(g3['units'].sum()), 'value_3m': v3,
                         'avg_order_value_3m': v3 / len(g3) if len(g3) else 0.0,
                         'active_months_6m': g6['month'].nunique(),
                         'days_since_last_order': abs((start - last_order[cid]).days),
                         'distinct_products_3m': len(set().union(*g3['products'])) if len(g3) else 0,
                         'month_of_year': m[5:], 'buys_next_month': int(cid in buyers)})
    data = pd.DataFrame(rows, columns=COLUMNS)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    data.to_parquet(out / 'customer_month.parquet', index=False)
    (out / 'validation_report.json').write_text(json.dumps({'rows': len(data), 'months': months}, indent=2))
    return data


if __name__ == '__main__':
    try:
        d = build()
    except BadInput as e:
        print(f'Stopped: {e}', file=sys.stderr)
        sys.exit(1)
    print(f'{len(d)} rows written')
