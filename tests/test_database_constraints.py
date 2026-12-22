import pytest
from psycopg import errors


@pytest.mark.regression
def test_primary_key_constraint(db_connection):
    with db_connection.cursor() as cursor:
        with pytest.raises(errors.UniqueViolation):
            cursor.execute(
                """
                INSERT INTO customers
                    (customer_id, full_name, email, city, created_at)
                VALUES
                    (101, 'Test Customer', 'test@example.com',
                     'Bengaluru', '2026-11-01')
                """
            )


@pytest.mark.regression
def test_unique_email_constraint(db_connection):
    with db_connection.cursor() as cursor:
        with pytest.raises(errors.UniqueViolation):
            cursor.execute(
                """
                INSERT INTO customers
                    (customer_id, full_name, email, city, created_at)
                VALUES
                    (999, 'Test Customer', 'arjun@example.com',
                     'Bengaluru', '2026-11-01')
                """
            )


@pytest.mark.regression
def test_not_null_constraint(db_connection):
    with db_connection.cursor() as cursor:
        with pytest.raises(errors.NotNullViolation):
            cursor.execute(
                """
                INSERT INTO customers
                    (customer_id, full_name, email, city, created_at)
                VALUES
                    (999, 'Test Customer', NULL,
                     'Bengaluru', '2026-11-01')
                """
            )


@pytest.mark.regression
@pytest.mark.parametrize(
    "customer_id, product_id",
    [
        (99999, 201),
        (101, 99999),
    ],
    ids=["unknown_customer", "unknown_product"],
)
def test_foreign_key_constraint(
    db_connection, customer_id, product_id
):
    with db_connection.cursor() as cursor:
        with pytest.raises(errors.ForeignKeyViolation):
            cursor.execute(
                """
                INSERT INTO orders
                    (order_id, customer_id, product_id,
                     quantity, total_amount, order_date, status)
                VALUES
                    (9999, %s, %s, 1, 799.00,
                     '2026-11-20', 'pending')
                """,
                (customer_id, product_id),
            )


@pytest.mark.regression
@pytest.mark.parametrize(
    "price, stock_quantity",
    [
        (0, 10),
        (-100, 10),
        (799, -5),
    ],
    ids=["zero_price", "negative_price", "negative_stock"],
)
def test_product_check_constraints(
    db_connection, price, stock_quantity
):
    with db_connection.cursor() as cursor:
        with pytest.raises(errors.CheckViolation):
            cursor.execute(
                """
                INSERT INTO products
                    (product_id, product_name, category,
                     price, stock_quantity)
                VALUES
                    (999, 'Test Product', 'Electronics', %s, %s)
                """,
                (price, stock_quantity),
            )


@pytest.mark.regression
@pytest.mark.parametrize(
    "quantity, total_amount, status",
    [
        (0, 799, "pending"),
        (-1, 799, "pending"),
        (1, 0, "pending"),
        (1, 799, "unknown"),
    ],
    ids=[
        "zero_quantity",
        "negative_quantity",
        "zero_amount",
        "invalid_status",
    ],
)
def test_order_check_constraints(
    db_connection, quantity, total_amount, status
):
    with db_connection.cursor() as cursor:
        with pytest.raises(errors.CheckViolation):
            cursor.execute(
                """
                INSERT INTO orders
                    (order_id, customer_id, product_id,
                     quantity, total_amount, order_date, status)
                VALUES
                    (9999, 101, 201, %s, %s,
                     '2026-11-20', %s)
                """,
                (quantity, total_amount, status),
            )