from utils.db_connection import get_connection


def load_data(customers, products, orders):
    with get_connection() as conn:
        with conn.cursor() as cursor:

            # Reload the sample dataset in a single transaction.
            cursor.execute(
                "TRUNCATE TABLE orders, products, customers"
            )

            cursor.executemany(
                """
                INSERT INTO customers
                    (customer_id, full_name, email, city, created_at)
                VALUES (%s, %s, %s, %s, %s)
                """,
                list(customers.itertuples(index=False, name=None)),
            )

            cursor.executemany(
                """
                INSERT INTO products
                    (product_id, product_name, category, price, stock_quantity)
                VALUES (%s, %s, %s, %s, %s)
                """,
                list(products.itertuples(index=False, name=None)),
            )

            cursor.executemany(
                """
                INSERT INTO orders
                    (order_id, customer_id, product_id, quantity,
                     total_amount, order_date, status)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                list(orders.itertuples(index=False, name=None)),
            )