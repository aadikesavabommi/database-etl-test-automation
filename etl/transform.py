from decimal import Decimal

import pandas as pd


def transform_customers(customers):
    customers = customers.copy()

    customers["full_name"] = customers["full_name"].str.strip()
    customers["email"] = customers["email"].str.strip().str.lower()
    customers["city"] = customers["city"].str.strip().str.title()
    customers["created_at"] = pd.to_datetime(
        customers["created_at"], format="%Y-%m-%d"
    ).dt.date

    return customers


def transform_products(products):
    products = products.copy()

    products["product_name"] = products["product_name"].str.strip()
    products["category"] = products["category"].str.strip().str.title()
    products["price"] = products["price"].map(Decimal)

    return products


def transform_orders(orders):
    orders = orders.copy()

    orders["status"] = orders["status"].str.strip().str.lower()
    orders["total_amount"] = orders["total_amount"].map(Decimal)
    orders["order_date"] = pd.to_datetime(
        orders["order_date"], format="%Y-%m-%d"
    ).dt.date

    return orders