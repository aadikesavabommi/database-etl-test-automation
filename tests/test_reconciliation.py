import pytest
from decimal import Decimal
from psycopg import sql


@pytest.mark.smoke
@pytest.mark.regression
@pytest.mark.parametrize(
    "table_name, source_index",
    [
        ("customers", 0),
        ("products", 1),
        ("orders", 2),
    ],
)
def test_source_to_target_count(
    db_connection, source_data, table_name, source_index
):
    expected_count = len(source_data[source_index])

    with db_connection.cursor() as cursor:
        query = sql.SQL("SELECT COUNT(*) FROM {}").format(
            sql.Identifier(table_name)
        )
        cursor.execute(query)
        actual_count = cursor.fetchone()[0]

    assert actual_count == expected_count, (
        f"{table_name}: Expected {expected_count} records, "
        f"found {actual_count}"
    )


@pytest.mark.regression
def test_customer_record_reconciliation(db_connection, source_data):
    customers = source_data[0]

    expected = {
        row.customer_id: (
            row.full_name.strip(),
            row.email.strip().lower(),
            row.city.strip().title(),
            row.created_at,
        )
        for row in customers.itertuples(index=False)
    }

    with db_connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT customer_id, full_name, email, city, created_at
            FROM customers
            """
        )

        actual = {
            row[0]: (row[1], row[2], row[3], row[4].isoformat())
            for row in cursor.fetchall()
        }

    assert actual == expected, "Customer source-to-target data mismatch"


@pytest.mark.regression
def test_product_record_reconciliation(db_connection, source_data):
    products = source_data[1]

    expected = {
        row.product_id: (
            row.product_name.strip(),
            row.category.strip().title(),
            Decimal(row.price),
            row.stock_quantity,
        )
        for row in products.itertuples(index=False)
    }

    with db_connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT product_id, product_name, category,
                   price, stock_quantity
            FROM products
            """
        )

        actual = {
            row[0]: row[1:]
            for row in cursor.fetchall()
        }

    assert actual == expected, "Product source-to-target data mismatch"


@pytest.mark.regression
def test_order_record_reconciliation(db_connection, source_data):
    orders = source_data[2]

    expected = {
        row.order_id: (
            row.customer_id,
            row.product_id,
            row.quantity,
            Decimal(row.total_amount),
            row.order_date,
            row.status.strip().lower(),
        )
        for row in orders.itertuples(index=False)
    }

    with db_connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT order_id, customer_id, product_id,
                   quantity, total_amount, order_date, status
            FROM orders
            """
        )

        actual = {
            row[0]: (
                row[1],
                row[2],
                row[3],
                row[4],
                row[5].isoformat(),
                row[6],
            )
            for row in cursor.fetchall()
        }

    assert actual == expected, "Order source-to-target data mismatch"