import logging

from etl.extract import extract_data
from etl.transform import (
    transform_customers,
    transform_products,
    transform_orders,
)
from etl.validate import validate_data
from etl.load import load_data

logger = logging.getLogger(__name__)


def run_etl():
    logger.info("Starting ETL pipeline")

    try:
        customers, products, orders = extract_data()

        logger.info(
            "Extracted %d customers, %d products and %d orders",
            len(customers),
            len(products),
            len(orders),
        )

        customers = transform_customers(customers)
        products = transform_products(products)
        orders = transform_orders(orders)

        logger.info("Data transformation completed")

        validate_data(customers, products, orders)
        logger.info("Data validation passed")

        load_data(customers, products, orders)
        logger.info("Data loaded into PostgreSQL successfully")

    except Exception:
        logger.exception("ETL pipeline failed")
        raise

    logger.info("ETL pipeline completed successfully")


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    run_etl()