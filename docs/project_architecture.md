# Online Retail Data Platform

## 1. Project Overview

The Online Retail Data Platform is an end-to-end data engineering project designed to extract, load, transform, validate, and analyze retail business data.

The platform uses Python for data extraction and loading, PostgreSQL for data storage, and dbt for data transformation and testing.

The ultimate goal is to transform raw retail data into structured analytical datasets that support business reporting and decision-making.

## 2. Data Platform Architecture

The platform follows this architecture:

**Supabase PostgreSQL → Python ETL Pipeline → Local PostgreSQL Data Warehouse → dbt Transformations → SQL Analytics**

### Architecture Components

#### 1. Source Database

- Technology: Supabase PostgreSQL.
- Schema: `shop`.
- Contains seven retail tables:
  - customers
  - addresses
  - categories
  - products
  - orders
  - order_items
  - payments
- Serves as the original source of retail data.
- The source database is read-only from the pipeline's perspective.

#### 2. Python ETL Pipeline

Python handles data extraction and loading.

Key responsibilities include:

- Connecting to the source and target databases.
- Extracting records from the seven source tables.
- Loading records into the warehouse staging schema.
- Using full loads and incremental extraction.
- Processing large datasets in chunks.
- Handling duplicate records through database upserts.
- Tracking incremental extraction watermarks.
- Applying retry mechanisms to database operations.
- Recording pipeline activities through logging.

#### 3. Data Warehouse

Technology: PostgreSQL.

Database: `retail_warehouse`.

The warehouse receives raw data from the Python ETL pipeline.

The `staging` schema stores the extracted source tables while preserving their original structures.

Seven staging tables are maintained:

- `staging.customers`
- `staging.addresses`
- `staging.categories`
- `staging.products`
- `staging.orders`
- `staging.order_items`
- `staging.payments`

#### 4. Data Transformation

Technology: dbt Core with the PostgreSQL adapter.

dbt transforms the raw staging data into analytical models through three logical layers:

**Staging Layer**

Cleans and standardizes source data.

**Intermediate Layer**

Combines related datasets and performs business calculations.

Examples include enriched order items, customer order summaries, and monthly sales performance.

**Marts Layer**

Creates analytical tables using a dimensional data model.

The main analytical tables include:

- `dim_customers`
- `dim_products`
- `dim_categories`
- `dim_dates`
- `fact_sales`

The fact table connects to the dimension tables through surrogate keys.

#### 5. Data Quality and Testing

Data quality is maintained through:

- Primary key validation.
- Duplicate record checks.
- Null value checks.
- Referential integrity checks.
- dbt uniqueness tests.
- dbt not-null tests.
- dbt relationship tests.
- dbt accepted-values tests.

The project also documents identified source-data quality issues.

#### 6. SQL Analytics

SQL is used to extract business insights from the analytical warehouse.

Five analytical queries were developed:

1. Monthly revenue and revenue growth.
2. Top five products per category.
3. Customer lifetime value and segmentation.
4. Payment success rate by payment method.
5. New versus returning customers by month.

## 3. Data Flow

The platform follows this processing sequence:

1. Retail data is stored in the Supabase PostgreSQL source database.
2. Python connects to the source database and extracts records.
3. Extracted records are loaded into the local PostgreSQL warehouse.
4. Raw records are stored in the staging schema.
5. dbt cleans and standardizes the staging data.
6. Intermediate models combine datasets and calculate business metrics.
7. dbt creates dimension and fact tables in the analytics layer.
8. Automated tests validate the transformed datasets.
9. SQL queries analyze the warehouse and generate business insights.

## 4. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data extraction and loading |
| Pandas | Data processing |
| SQLAlchemy | Database connectivity |
| Psycopg2 | PostgreSQL connectivity |
| Tenacity | Retry handling |
| PostgreSQL | Data warehouse |
| Supabase | Source database |
| dbt Core | Data transformation and testing |
| SQL | Data analysis |
| Git and GitHub | Version control and project hosting |
| pgAdmin 4 | Database management |

## 5. Data Warehouse Design

The analytical warehouse follows a star-schema design.

The central fact table is:

`analytics.fact_sales`

It connects to four dimension tables:

- `analytics.dim_customers`
- `analytics.dim_products`
- `analytics.dim_categories`
- `analytics.dim_dates`

This structure makes it easier to analyze sales by customer, product, category, and date.

## 6. Expected Business Value

The platform helps retail business stakeholders:

- Monitor monthly revenue performance.
- Identify high-performing products and categories.
- Understand customer purchasing behaviour.
- Identify high-value customers.
- Evaluate payment method performance.
- Monitor customer acquisition and retention.

## 7. Conclusion

The Online Retail Data Platform demonstrates an end-to-end data engineering workflow, covering data extraction, loading, transformation, data quality validation, dimensional modelling, and business analytics.