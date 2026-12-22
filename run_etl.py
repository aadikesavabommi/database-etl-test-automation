from etl.extract import extract_data
from etl.transform import (
    transform_customers,
    transform_products,
    transform_orders,
)
from etl.validate import validate_data
from etl.load import load_data


def run_etl():
    print("Starting ETL pipeline...")

    customers, products, orders = extract_data()
    print("Extraction completed")

    customers = transform_customers(customers)
    products = transform_products(products)
    orders = transform_orders(orders)
    print("Transformation completed")

    validate_data(customers, products, orders)
    print("Data validation passed")

    load_data(customers, products, orders)
    print("Data loaded successfully")

    print(f"Customers: {len(customers)}")
    print(f"Products: {len(products)}")
    print(f"Orders: {len(orders)}")

    print("ETL pipeline completed successfully")


if __name__ == "__main__":
    run_etl()