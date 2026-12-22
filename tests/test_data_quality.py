import pytest
from psycopg import sql


@pytest.mark.regression
@pytest.mark.parametrize(
    "table_name, primary_key",
    [
        ("customers", "customer_id"),
        ("products", "product_id"),
        ("orders", "order_id"),
    ],
)
def test_no_duplicate_ids(db_connection, table_name, primary_key):
    with db_connection.cursor() as cursor:
        query = sql.SQL(
            """
            SELECT {}, COUNT(*)
            FROM {}
            GROUP BY {}
            HAVING COUNT(*) > 1
            """
        ).format(
            sql.Identifier(primary_key),
            sql.Identifier(table_name),
            sql.Identifier(primary_key),
        )

        cursor.execute(query)
        duplicates = cursor.fetchall()

    assert not duplicates, f"{table_name}: Duplicate IDs found"


@pytest.mark.regression
def test_no_duplicate_customer_emails(db_connection):
    with db_connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT email, COUNT(*)
            FROM customers
            GROUP BY email
            HAVING COUNT(*) > 1
            """
        )

        duplicates = cursor.fetchall()

    assert not duplicates, "Duplicate customer emails found"


@pytest.mark.regression
def test_customer_fields_not_blank(db_connection):
    with db_connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT customer_id
            FROM customers
            WHERE TRIM(full_name) = ''
               OR TRIM(email) = ''
               OR TRIM(city) = ''
            """
        )

        invalid_records = cursor.fetchall()

    assert not invalid_records, (
        f"Customers with blank fields: {invalid_records}"
    )


@pytest.mark.regression
@pytest.mark.parametrize(
    "table_name",
    ["customers", "products", "orders"],
)
def test_no_missing_values(db_connection, table_name):
    with db_connection.cursor() as cursor:
        query = sql.SQL(
            "SELECT * FROM {}"
        ).format(sql.Identifier(table_name))

        cursor.execute(query)
        records = cursor.fetchall()

    for record in records:
        assert None not in record, (
            f"{table_name}: Missing value found in {record}"
        )


@pytest.mark.regression
def test_orders_have_valid_customers(db_connection):
    with db_connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT o.order_id
            FROM orders o
            LEFT JOIN customers c
                ON o.customer_id = c.customer_id
            WHERE c.customer_id IS NULL
            """
        )

        invalid_orders = cursor.fetchall()

    assert not invalid_orders, (
        f"Orders with invalid customers: {invalid_orders}"
    )


@pytest.mark.regression
def test_orders_have_valid_products(db_connection):
    with db_connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT o.order_id
            FROM orders o
            LEFT JOIN products p
                ON o.product_id = p.product_id
            WHERE p.product_id IS NULL
            """
        )

        invalid_orders = cursor.fetchall()

    assert not invalid_orders, (
        f"Orders with invalid products: {invalid_orders}"
    )