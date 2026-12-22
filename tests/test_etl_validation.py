import pandas as pd
import pytest
from decimal import Decimal

from etl.transform import (
    transform_customers,
    transform_products,
    transform_orders,
)
from etl.validate import validate_data


@pytest.fixture
def transformed_data(source_data):
    customers, products, orders = source_data

    return (
        transform_customers(customers),
        transform_products(products),
        transform_orders(orders),
    )


@pytest.mark.regression
def test_reject_duplicate_customer_id(transformed_data):
    customers, products, orders = transformed_data

    customers = pd.concat(
        [customers, customers.iloc[[0]]],
        ignore_index=True,
    )

    with pytest.raises(ValueError, match="Duplicate IDs found"):
        validate_data(customers, products, orders)


@pytest.mark.regression
def test_reject_missing_customer_email(transformed_data):
    customers, products, orders = transformed_data

    customers.loc[0, "email"] = None

    with pytest.raises(ValueError, match="Missing values found"):
        validate_data(customers, products, orders)


@pytest.mark.regression
def test_reject_duplicate_customer_email(transformed_data):
    customers, products, orders = transformed_data

    customers.loc[1, "email"] = customers.loc[0, "email"]

    with pytest.raises(
        ValueError, match="Duplicate customer emails found"
    ):
        validate_data(customers, products, orders)


@pytest.mark.regression
@pytest.mark.parametrize(
    "price",
    [Decimal("0.00"), Decimal("-100.00")],
)
def test_reject_invalid_product_price(transformed_data, price):
    customers, products, orders = transformed_data

    products.loc[0, "price"] = price

    with pytest.raises(ValueError, match="Product price must be positive"):
        validate_data(customers, products, orders)


@pytest.mark.regression
def test_reject_negative_stock(transformed_data):
    customers, products, orders = transformed_data

    products.loc[0, "stock_quantity"] = -5

    with pytest.raises(ValueError, match="Stock quantity cannot be negative"):
        validate_data(customers, products, orders)


@pytest.mark.regression
@pytest.mark.parametrize("quantity", [0, -2])
def test_reject_invalid_order_quantity(transformed_data, quantity):
    customers, products, orders = transformed_data

    orders.loc[0, "quantity"] = quantity

    with pytest.raises(ValueError, match="Order quantity must be positive"):
        validate_data(customers, products, orders)


@pytest.mark.regression
def test_reject_invalid_order_status(transformed_data):
    customers, products, orders = transformed_data

    orders.loc[0, "status"] = "unknown"

    with pytest.raises(ValueError, match="Invalid order status found"):
        validate_data(customers, products, orders)


@pytest.mark.regression
def test_reject_incorrect_order_total(transformed_data):
    customers, products, orders = transformed_data

    orders.loc[0, "total_amount"] = Decimal("100.00")

    with pytest.raises(ValueError, match="Order 1001: Expected"):
        validate_data(customers, products, orders)


@pytest.mark.regression
def test_reject_unknown_customer(transformed_data):
    customers, products, orders = transformed_data

    orders.loc[0, "customer_id"] = 99999

    with pytest.raises(ValueError, match="Orders contain unknown customers"):
        validate_data(customers, products, orders)


@pytest.mark.regression
def test_reject_unknown_product(transformed_data):
    customers, products, orders = transformed_data

    orders.loc[0, "product_id"] = 99999

    with pytest.raises(ValueError, match="Orders contain unknown products"):
        validate_data(customers, products, orders)


@pytest.mark.regression
@pytest.mark.parametrize(
    "dataset_index, dataset_name",
    [
        (0, "customers"),
        (1, "products"),
        (2, "orders"),
    ],
)
def test_reject_empty_dataset(
    transformed_data, dataset_index, dataset_name
):
    datasets = list(transformed_data)

    datasets[dataset_index] = datasets[dataset_index].iloc[0:0]

    with pytest.raises(
        ValueError, match=f"{dataset_name}: No records found"
    ):
        validate_data(*datasets)