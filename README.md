# Online Retail Data Platform

An end-to-end data engineering project that extracts, loads, transforms, validates, and analyzes retail business data using Python, PostgreSQL, and dbt.

## Project Overview

The Online Retail Data Platform demonstrates how raw retail data can be transformed into structured analytical datasets for business intelligence and decision-making.

The platform extracts data from a Supabase PostgreSQL database, loads it into a local PostgreSQL data warehouse, transforms it using dbt, and performs business analysis using SQL.

## Architecture

**Supabase PostgreSQL → Python ETL Pipeline → PostgreSQL Data Warehouse → dbt Transformations → SQL Analytics**

### Architecture Components

| Component | Technology | Purpose |
|---|---|---|
| Source Database | Supabase PostgreSQL | Stores original retail data |
| ETL Pipeline | Python | Extracts and loads data |
| Data Processing | Pandas | Processes extracted records |
| Database Connectivity | SQLAlchemy, Psycopg2 | Connects to PostgreSQL |
| Retry Handling | Tenacity | Retries selected database operations |
| Data Warehouse | PostgreSQL | Stores staging and analytical data |
| Transformation | dbt Core | Cleans and transforms datasets |
| Analytics | SQL | Generates business insights |
| Version Control | Git and GitHub | Tracks project development |

## Source Data

The source database contains seven retail tables:

1. Customers
2. Addresses
3. Categories
4. Products
5. Orders
6. Order Items
7. Payments

The initial extraction contained **7,565 records** across the seven tables.

The source database is treated as read-only.

## ETL Pipeline

The Python ETL pipeline handles:

- Source and target database connections.
- Full data extraction.
- Incremental extraction using `updated_at`.
- Chunked processing for large datasets.
- Database upserts to handle existing records.
- Incremental watermark tracking.
- Retry handling for selected database operations.
- Pipeline logging.

Raw data is loaded into the PostgreSQL warehouse under the `staging` schema.

## Data Warehouse

The warehouse database is named:

`retail_warehouse`

The project uses three dbt transformation layers.

### 1. Staging Layer

Contains cleaned and standardized versions of the seven source tables.

### 2. Intermediate Layer

Combines related datasets and performs business calculations.

Examples:

- Enriched order items.
- Customer order summaries.
- Monthly sales performance.

### 3. Marts Layer

Contains the analytical star schema.

**Fact table:**

- `analytics.fact_sales`

**Dimension tables:**

- `analytics.dim_customers`
- `analytics.dim_products`
- `analytics.dim_categories`
- `analytics.dim_dates`

The fact table has one record per order item and connects to the four dimension tables through surrogate keys.

## Data Quality and Testing

The project includes:

- Candidate primary key validation.
- Duplicate record checks.
- Null value checks.
- Referential integrity checks.
- dbt uniqueness tests.
- dbt not-null tests.
- dbt relationship tests.
- dbt accepted-values tests.

The dbt test suite contains 29 tests, all of which passed during validation.

Identified source-data quality findings are documented in `docs/data_quality_findings.md`.

## SQL Business Analytics

Five SQL analysis queries were developed.

| File | Analysis |
|---|---|
| `01_monthly_revenue_growth.sql` | Monthly revenue and growth using LAG |
| `02_top_5_products_per_category.sql` | Top five products per category |
| `03_customer_lifetime_value.sql` | Customer lifetime value and segmentation |
| `04_payment_success_rate.sql` | Payment success rate by payment method |
| `05_new_vs_returning_customers.sql` | Monthly new and returning customers |

## Selected Business Insights

The analysis produced the following findings:

- October recorded the highest completed monthly revenue at ₦7,491,610.
- February recorded the highest month-over-month revenue growth at 697.57%.
- Smart Watch was the highest-revenue product, generating ₦3,290,000 in net sales.
- Pay on Delivery recorded the highest payment success rate at 79.55%.
- Bank Transfer generated the highest successful payment amount at ₦13,860,660.
- October recorded the highest monthly customer activity, with 91 purchasing customers, including 72 returning customers.

December's results represent an incomplete month and should not be interpreted as final monthly performance.

## Project Structure

```text
retail-data-platform/
│
├── dbt_project/
│   └── retail_analytics/
│       ├── models/
│       │   ├── staging/
│       │   ├── intermediate/
│       │   └── marts/
│       ├── seeds/
│       ├── macros/
│       ├── snapshots/
│       └── dbt_project.yml
│
├── docs/
│   ├── project_architecture.md
│   ├── data_warehouse_erd.md
│   └── data_quality_findings.md
│
├── logs/
│
├── sql/
│   ├── 01_monthly_revenue_growth.sql
│   ├── 02_top_5_products_per_category.sql
│   ├── 03_customer_lifetime_value.sql
│   ├── 04_payment_success_rate.sql
│   └── 05_new_vs_returning_customers.sql
│
├── src/
│   ├── database.py
│   ├── load_all_tables.py
│   └── other inspection and validation scripts
│
├── tests/
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## Getting Started

### Prerequisites

- Python
- PostgreSQL
- pgAdmin 4
- Git
- dbt Core with the PostgreSQL adapter

### 1. Clone the Repository

```bash
git clone <your-github-repository-url>
```

Navigate into the project:

```bash
cd retail-data-platform
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it in Git Bash:

```bash
source .venv/Scripts/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

Install dbt:

```bash
python -m pip install dbt-postgres
```

### 4. Configure Environment Variables

Create a `.env` file in the project root containing the required source and target PostgreSQL connection settings.

Configure the dbt profile separately in:

`~/.dbt/profiles.yml`

Never commit database passwords or other credentials to GitHub.

### 5. Run the Python ETL Pipeline

From the project root:

```bash
python src/load_all_tables.py
```

### 6. Run dbt Transformations

Navigate into the dbt project directory:

```bash
cd dbt_project/retail_analytics
```

Validate the dbt connection:

```bash
dbt debug
```

Run the transformations:

```bash
dbt run
```

Run the automated tests:

```bash
dbt test
```

Load the seed data:

```bash
dbt seed
```

### 7. Run SQL Analytics

Open the SQL files in the `sql/` directory using pgAdmin 4 and execute the queries against the warehouse.

## Documentation

Additional project documentation is available in the `docs/` directory:

- `project_architecture.md`
- `data_warehouse_erd.md`
- `data_quality_findings.md`

## Project Objectives

This project demonstrates practical experience with:

- Python-based ETL development.
- PostgreSQL database management.
- Incremental data extraction.
- Data warehouse design.
- dbt transformation workflows.
- Dimensional modelling and star schemas.
- Data quality validation.
- SQL analytical functions.
- Business-oriented data analysis.
- Git version control.

## Conclusion

The Online Retail Data Platform demonstrates an end-to-end data engineering workflow, transforming raw retail data into reliable analytical datasets and meaningful business insights.