import pytest

from run_etl import run_etl
from utils.db_connection import get_connection
from psycopg import errors

from etl.extract import extract_data
from etl.transform import (
    transform_customers,
    transform_products,
    transform_orders,
)
from etl.load import load_data


def get_database_snapshot():
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM customers ORDER BY customer_id"
            )
            customers = cursor.fetchall()

            cursor.execute(
                "SELECT * FROM products ORDER BY product_id"
            )
            products = cursor.fetchall()

            cursor.execute(
                "SELECT * FROM orders ORDER BY order_id"
            )
            orders = cursor.fetchall()

    return {
        "customers": customers,
        "products": products,
        "orders": orders,
    }


@pytest.mark.regression
def test_etl_repeatability(loaded_database):
    before = get_database_snapshot()

    run_etl()

    after = get_database_snapshot()

    assert after == before, (
        "Database records changed after repeated ETL execution"
    )


@pytest.mark.regression
def test_etl_rollback_on_load_failure(loaded_database):
    before = get_database_snapshot()

    customers, products, orders = extract_data()

    customers = transform_customers(customers)
    products = transform_products(products)
    orders = transform_orders(orders)

    # Introduce an invalid reference to force a database failure.
    orders.loc[orders.index[-1], "product_id"] = 99999

    with pytest.raises(errors.ForeignKeyViolation):
        load_data(customers, products, orders)

    after = get_database_snapshot()

    assert after == before, (
        "Database records were not restored after ETL failure"
    )