# Dataset from the shop tables

**What I built.** `make data` builds `customer_month.parquet` from the three tables. Tests cover AC1 to AC5 with small hand-made tables.

**What I fixed after review.** `days_since_last_order` used each customer's last order over all the data, so an order inside month t (or later) leaked into the feature. It now uses only the orders in the 6 months before t. `tests/test_rules.py::test_ac3_orders_inside_t_change_only_the_target` adds an order inside t and checks that only the target changes.
