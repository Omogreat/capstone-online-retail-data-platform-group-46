# Online Retail Data Platform

An end-to-end data engineering project that extracts, loads, transforms, validates, and analyzes retail business data using Python, PostgreSQL, and dbt.

## Project Overview

The Online Retail Data Platform demonstrates how raw retail data can be transformed into structured analytical datasets for business intelligence and decision-making.

The platform extracts data from a Supabase PostgreSQL database, loads it into a local PostgreSQL data warehouse, transforms it using dbt, and performs business analysis using SQL.

## Architecture

```mermaid
flowchart TD
    A["Supabase PostgreSQL<br/>Source Database"]
    B["Python ETL Pipeline<br/>Extraction and Loading"]
    C["PostgreSQL Data Warehouse<br/>retail_warehouse"]
    D["dbt Transformations"]
    E["Staging Layer"]
    F["Intermediate Layer"]
    G["Analytics Marts"]
    H["SQL Business Analytics"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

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

The marts layer contains the analytical star schema, with its models materialized in the PostgreSQL analytics schema.

**Fact tables:**

- `analytics.fact_sales` — stores sales transactions at the order-item level.
- `analytics.fact_payments` — stores payment transaction records for payment performance analysis.

**Dimension tables:**

- `analytics.dim_customers`
- `analytics.dim_products`
- `analytics.dim_categories`
- `analytics.dim_dates`

The `fact_sales` table contains one record per order item and connects to four dimension tables through surrogate keys.

The `fact_payments` table contains individual payment transaction records, including payment method, payment status, transaction reference, payment amount, and payment timestamps. It supports payment performance and transaction analysis.

## Warehouse Entity Relationship Diagram (ERD)

[View the Warehouse ERD](docs/warehouse_erd.md)

### Fact Tables and Grain

- `analytics.fact_sales`: One record per order item (individual product line).
- `analytics.fact_payments`: One record per payment transaction.

### Design Decision

The warehouse uses a star-schema design for sales analysis. The payments fact table is maintained separately to support payment transaction and performance analysis.

The diagram below illustrates the sales star schema and the separate payments fact table.

```mermaid
erDiagram
    DIM_CUSTOMERS ||--o{ FACT_SALES : "customer_key"
    DIM_PRODUCTS ||--o{ FACT_SALES : "product_key"
    DIM_CATEGORIES ||--o{ FACT_SALES : "category_key"
    DIM_DATES ||--o{ FACT_SALES : "date_key"

    DIM_CUSTOMERS {
        varchar customer_key PK
        bigint customer_id
        varchar full_name
        varchar email
        date signup_date
        boolean is_active
    }

    DIM_PRODUCTS {
        varchar product_key PK
        bigint product_id
        integer category_id
        varchar sku
        varchar product_name
        numeric unit_price
        numeric cost_price
    }

    DIM_CATEGORIES {
        varchar category_key PK
        integer category_id
        varchar category_name
        varchar description
    }

    DIM_DATES {
        integer date_key PK
        date date_day
        integer year
        integer quarter
        integer month
        varchar month_name
        integer day
        varchar day_name
        boolean is_weekend
    }

    FACT_SALES {
        varchar sales_key PK
        bigint order_item_id
        bigint order_id
        varchar customer_key FK
        varchar product_key FK
        varchar category_key FK
        integer date_key FK
        integer quantity
        numeric unit_price
        numeric discount_pct
        numeric gross_amount
        numeric discount_amount
        numeric net_sales_amount
        varchar order_status
        timestamptz updated_at
    }

    FACT_PAYMENTS {
        bigint payment_id PK
        bigint order_id
        varchar payment_method
        varchar payment_status
        numeric amount
        varchar transaction_ref
        timestamptz paid_at
        timestamptz created_at
        timestamptz updated_at
    }
```

## Data Quality and Testing

The project applies data quality checks at both the source-data inspection and transformation stages.

**Source Data Validation:**
- Candidate primary key validation.
- Duplicate record checks.
- Null value checks.
- Referential integrity checks.

**Automated dbt Tests:**
- Uniqueness tests.
- Not-null tests.
- Relationship tests.
- Accepted-values tests.

The dbt test suite contains 34 automated data quality tests, all of which passed during the latest validation.

Identified source-data quality issues and their corresponding resolutions are documented in `docs/data_quality.md`.

## dbt Lineage Graph

The dbt lineage graph illustrates the dependencies between source definitions, staging models, intermediate models, and analytical marts.

![dbt Lineage Graph](docs/dbt_lineage_graph.png)

## SQL Business Analytics

The project includes five SQL business analysis queries, consolidated in `sql/analysis_queries.sql`.

| Analysis | Description |
|---|---|
| Monthly Revenue and Growth | Analyzes monthly revenue performance and month-over-month growth. |
| Top 5 Products per Category | Identifies the five highest-performing products in each product category. |
| Customer Lifetime Value | Evaluates customer spending and categorizes customers based on their lifetime value. |
| Payment Success Rate | Compares payment success rates across different payment methods. |
| New vs Returning Customers | Analyzes monthly customer acquisition and retention patterns. |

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
│   ├── cover_page.md
│   ├── project_architecture.md
│   ├── warehouse_erd.md
│   ├── data_quality.md
│   └── dbt_lineage_graph.png
├── logs/
│
├── sql/
│   └── analysis_queries.sql
│
├── src/
│   ├── database.py
│   ├── main.py
│   ├── full_load.py
│   ├── load_categories.py
│   ├── inspect_primary_keys.py
│   ├── inspect_row_counts.py
│   ├── inspect_constraints.py
│   ├── inspect_table_structure.py
│   ├── inspect_data_integrity.py
│   ├── inspect_source.py
│   ├── inspect_update_dates.py
│   ├── test_both_connections.py
│   └── test_database_connection.py
│
├── tests/
│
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
git clone https://github.com/Omogreat/capstone-online-retail-data-platform-group-46.git
```

Navigate into the project:

```bash
cd capstone-online-retail-data-platform-group-46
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

Create a `.env` file in the project root directory and add the required source and target PostgreSQL connection settings.

```env
# Supabase source database
SOURCE_DB_USER=your_source_username
SOURCE_DB_PASSWORD=your_source_password
SOURCE_DB_HOST=your_source_host
SOURCE_DB_PORT=5432
SOURCE_DB_NAME=your_source_database

# Local PostgreSQL target database
TARGET_DB_USER=your_local_username
TARGET_DB_PASSWORD=your_local_password
TARGET_DB_HOST=localhost
TARGET_DB_PORT=5432
TARGET_DB_NAME=retail_warehouse
```

Configure the dbt profile separately in:

`~/.dbt/profiles.yml`

Never commit database passwords or other credentials to GitHub.

### 5. Run the Python ETL Pipeline

From the project root:

```bash
python src/main.py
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

Load the seed data:

```bash
dbt seed
```

Run the transformations:

```bash
dbt run
```

Run the automated tests:

```bash
dbt test
```

### 7. Run SQL Analytics

The project includes five SQL business analysis queries in `sql/analysis_queries.sql`.

To execute the queries:

1. Open pgAdmin 4 and connect to your local PostgreSQL server.
2. Select the `retail_warehouse` database.
3. Open the Query Tool.
4. Open `sql/analysis_queries.sql` in the Query Tool.
5. Execute the queries individually to view the results of each business analysis.

## Documentation

Additional project documentation is available in the `docs/` directory:

- `cover_page.md`
- `project_architecture.md`
- `warehouse_erd.md`
- `data_quality.md`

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

The Online Retail Data Platform demonstrates an end-to-end data engineering workflow, integrating Python, PostgreSQL, and dbt to extract, load, transform, and validate retail data.

The project transforms raw source data into structured analytical datasets using a dimensional warehouse design, automated data quality testing, and SQL business analytics.

The resulting platform provides reliable data for evaluating sales performance, customer behaviour, product performance, and payment trends, demonstrating how data engineering supports data-driven business decisions.