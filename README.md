# Database and ETL Test Automation

[![Database and ETL Tests](https://github.com/aadikesavabommi/database-etl-test-automation/actions/workflows/etl-tests.yml/badge.svg)](https://github.com/aadikesavabommi/database-etl-test-automation/actions/workflows/etl-tests.yml)

A Python-based test automation framework for validating an e-commerce ETL pipeline and PostgreSQL database.

I built this project to explore how automated testing can help identify data quality issues, validate business rules and ensure that data remains accurate throughout an ETL process.

## Project Overview

The pipeline processes customer, product and order data from CSV files, applies data transformations, validates business rules and loads the processed records into PostgreSQL.

Automated tests verify that the loaded data matches the source, database constraints work correctly and failed transactions do not leave the database in an inconsistent state.

## Tech Stack

- Python 3.12
- PostgreSQL 16
- SQL
- Pandas
- Psycopg
- Pytest
- Pytest HTML
- Python-dotenv
- Git and GitHub Actions
- Linux (Ubuntu / WSL)

## Architecture

```text
Source CSV Files
       |
       v
Extract Data
       |
       v
Transform Data
       |
       v
Validate Data
       |
       v
Load into PostgreSQL
       |
       v
Automated Database and ETL Tests
       |
       v
HTML Reports and Execution Logs
```

## Dataset

The project uses synthetic e-commerce data.

| Dataset | Records |
|---------|--------:|
| Customers | 10 |
| Products | 10 |
| Orders | 15 |
| Total | 35 |

The source data includes inconsistent capitalization and unnecessary whitespace to demonstrate realistic data cleaning scenarios.

## Key Features

- CSV extraction and data transformation using Pandas.
- Email, customer name, category and order status normalization.
- Decimal-based monetary calculations.
- Source-to-target record and count reconciliation.
- Primary key, foreign key and duplicate record validation.
- Business rule and financial reconciliation testing.
- Negative testing for invalid source data.
- PostgreSQL constraint validation.
- ETL repeatability and transaction rollback testing.
- Automated HTML reports and execution logs.
- GitHub Actions with a temporary PostgreSQL service.

## Project Structure

```text
database-etl-test-automation/
├── .github/
│   └── workflows/
│       └── etl-tests.yml
├── data/
│   └── source/
│       ├── customers.csv
│       ├── products.csv
│       └── orders.csv
├── database/
│   └── schema.sql
├── etl/
│   ├── extract.py
│   ├── transform.py
│   ├── validate.py
│   └── load.py
├── tests/
│   ├── test_reconciliation.py
│   ├── test_data_quality.py
│   ├── test_business_rules.py
│   ├── test_etl_validation.py
│   ├── test_database_constraints.py
│   └── test_etl_reliability.py
├── utils/
│   └── db_connection.py
├── .env.example
├── .gitignore
├── conftest.py
├── pytest.ini
├── requirements.txt
├── run_etl.py
├── LICENSE
└── README.md
```

## Test Coverage

| Test Category | Test Cases |
|---------------|-----------:|
| Source-to-target reconciliation | 6 |
| Data quality | 10 |
| Business rules | 7 |
| Negative ETL validation | 15 |
| Database constraints | 12 |
| ETL reliability | 2 |
| Total | 52 |

The framework also includes four smoke tests for essential database and ETL checks. These are a subset of the regression suite.

## Business Validation Results

The following order totals were reconciled against the source dataset.

| Order Status | Orders | Total Amount (INR) |
|--------------|-------:|-------------------:|
| Completed | 10 | 23,430.00 |
| Pending | 3 | 10,296.00 |
| Cancelled | 2 | 1,794.00 |
| Total | 15 | 35,520.00 |

Only completed orders are included in the completed sales calculation.

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/aadikesavabommi/database-etl-test-automation.git
cd database-etl-test-automation
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
```

### 3. Set up PostgreSQL

Install PostgreSQL if it is not already available.

```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo service postgresql start
```

Open the PostgreSQL console.

```bash
sudo -u postgres psql
```

Create a dedicated test database and user.

```sql
CREATE USER etl_user;
\password etl_user
CREATE DATABASE ecommerce_etl OWNER etl_user;
\q
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

Update the `.env` file with your local database credentials.

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=ecommerce_etl
DB_USER=etl_user
DB_PASSWORD=your_password_here
```

The `.env` file is excluded from version control.

### 5. Initialize the database schema

```bash
psql -h localhost -p 5432 -U etl_user \
  -d ecommerce_etl -v ON_ERROR_STOP=1 \
  -f database/schema.sql
```

### 6. Execute the ETL pipeline

```bash
python run_etl.py
```

## Running Tests

Create directories for generated reports and logs.

```bash
mkdir -p reports logs
```

Run the complete test suite:

```bash
python -m pytest
```

Run smoke tests:

```bash
python -m pytest -m smoke
```

Run regression tests:

```bash
python -m pytest -m regression
```

Generate an HTML report:

```bash
python -m pytest --html=reports/report.html --self-contained-html
```

Execution logs are available in `logs/test_execution.log`.

## Test Results

| Metric | Result |
|--------|--------|
| Local regression tests | 52 passed |
| Local smoke tests | 4 passed |
| Local regression failures | 0 |
| Initial GitHub Actions run | Successful |
| Initial CI execution time | 54 seconds |

## Continuous Integration

GitHub Actions automatically runs the workflow on pushes and pull requests targeting the main branch.

The workflow starts a temporary PostgreSQL 16 service, installs Python dependencies, initializes the database schema and executes the smoke and regression suites.

HTML reports and execution logs are uploaded as workflow artifacts and retained for 30 days.

The workflow can also be triggered manually from the Actions tab.

## Design Decisions and Limitations

- The project uses synthetic data and does not contain real customer information.
- Each order contains a single product with a fixed product price.
- Taxes, discounts, refunds and historical price changes are outside the current scope.
- The ETL pipeline uses a full-refresh approach rather than incremental loading.
- Validation focuses on the supplied dataset and business rules, not every possible malformed input or schema change.
- Large-scale performance testing is outside the current scope.

**Important:** The ETL load operation truncates existing tables before inserting records. Always use a dedicated test database. Never point this framework at a production database.

## What I Learned

- Building an ETL pipeline with Python and PostgreSQL.
- Writing SQL queries for data quality and reconciliation.
- Designing positive and negative database test scenarios.
- Testing database constraints and transaction rollback.
- Managing database credentials using environment variables.
- Integrating database testing into a CI/CD pipeline.

## Author

**Aadi Kesava Bommi**

Interested in Software Test Engineering, Database Testing, Network Automation and Python-based Test Automation.

[GitHub Profile](https://github.com/aadikesavabommi)

## License

This project is licensed under the MIT License.