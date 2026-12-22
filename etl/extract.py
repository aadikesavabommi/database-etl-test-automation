from pathlib import Path

import pandas as pd


SOURCE_DIR = Path(__file__).resolve().parents[1] / "data" / "source"


def extract_data():
    """Read the source CSV files for ETL processing."""
    customers = pd.read_csv(SOURCE_DIR / "customers.csv")
    products = pd.read_csv(
        SOURCE_DIR / "products.csv",
        dtype={"price": str},
    )
    orders = pd.read_csv(
        SOURCE_DIR / "orders.csv",
        dtype={"total_amount": str},
    )

    return customers, products, orders