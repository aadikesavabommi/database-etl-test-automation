import pytest
from decimal import Decimal


@pytest.mark.regression
def test_product_prices_are_positive(db_connection):
    with db_connection.cursor() as cursor:
        cursor.execute(
            "SELECT product_id FROM products WHERE price <= 0"
        )
        invalid_products = cursor.fetchall()

    assert not invalid_products, (
        f"Products with invalid prices: {invalid_products}"
    )


@pytest.mark.regression
def test_stock_quantity_is_non_negative(db_connection):
    with db_connection.cursor() as cursor:
        cursor.execute(
            "SELECT product_id FROM products WHERE stock_quantity < 0"
        )
        invalid_products = cursor.fetchall()

    assert not invalid_products, (
        f"Products with negative stock: {invalid_products}"
    )


@pytest.mark.regression
def test_order_quantities_are_positive(db_connection):
    with db_connection.cursor() as cursor:
        cursor.execute(
            "SELECT order_id FROM orders WHERE quantity <= 0"
        )
        invalid_orders = cursor.fetchall()

    assert not invalid_orders, (
        f"Orders with invalid quantities: {invalid_orders}"
    )


@pytest.mark.regression
def test_order_status_is_valid(db_connection):
    with db_connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT order_id, status
            FROM orders
            WHERE status NOT IN ('pending', 'completed', 'cancelled')
            """
        )
        invalid_orders = cursor.fetchall()

    assert not invalid_orders, (
        f"Orders with invalid statuses: {invalid_orders}"
    )


@pytest.mark.smoke
@pytest.mark.regression
def test_order_total_calculation(db_connection):
    with db_connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT o.order_id, o.total_amount,
                   o.quantity * p.price AS expected_total
            FROM orders o
            JOIN products p ON o.product_id = p.product_id
            WHERE o.total_amount <> o.quantity * p.price
            """
        )
        mismatches = cursor.fetchall()

    assert not mismatches, (
        f"Incorrect order totals: {mismatches}"
    )


@pytest.mark.regression
def test_revenue_by_order_status(db_connection, source_data):
    orders = source_data[2]
    expected = {}

    for order in orders.itertuples(index=False):
        status = order.status.strip().lower()
        amount = Decimal(order.total_amount)

        count, total = expected.get(status, (0, Decimal("0")))
        expected[status] = (count + 1, total + amount)

    with db_connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT status, COUNT(*), SUM(total_amount)
            FROM orders
            GROUP BY status
            """
        )

        actual = {
            status: (count, total)
            for status, count, total in cursor.fetchall()
        }

    assert actual == expected, "Revenue reconciliation mismatch"


@pytest.mark.regression
def test_completed_sales_revenue(db_connection):
    with db_connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT SUM(total_amount)
            FROM orders
            WHERE status = 'completed'
            """
        )

        revenue = cursor.fetchone()[0]

    assert revenue == Decimal("23430.00")