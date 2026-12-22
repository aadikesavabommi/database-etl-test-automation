import pytest

from etl.extract import extract_data
from run_etl import run_etl
from utils.db_connection import get_connection


@pytest.fixture
def source_data():
    return extract_data()


@pytest.fixture(scope="session")
def loaded_database():
    run_etl()


@pytest.fixture
def db_connection(loaded_database):
    with get_connection() as conn:
        try:
            yield conn
        finally:
            conn.rollback()