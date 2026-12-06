# Online Retail Data Platform

## 1. Project Overview

The Online Retail Data Platform is an end-to-end data engineering project designed to extract, load, transform, validate, and analyze retail business data.

The platform uses Python for data extraction and loading, PostgreSQL for data storage, and dbt for data transformation and testing.

The ultimate goal is to transform raw retail data into structured analytical datasets that support business reporting and decision-making.

## 2. Data Platform Architecture

The platform follows this architecture:

```mermaid
flowchart TD
    A["Supabase PostgreSQL<br/>Source Database: shop schema"]
    B["Python ETL Pipeline"]
    C["Local PostgreSQL Data Warehouse<br/>retail_warehouse"]
    D["Staging Schema<br/>7 Raw Source Tables"]
    E["dbt Staging Layer<br/>Cleaning and Standardization"]
    F["dbt Intermediate Layer<br/>Business Logic and Transformations"]
    G["dbt Marts Layer<br/>Dimensional Data Models"]

    H["fact_sales"]
    I["fact_payments"]
    J["dim_customers"]
    K["dim_products"]
    L["dim_categories"]
    M["dim_dates"]

    N["SQL Analytics<br/>5 Business Questions"]

    A -->|"Data Extraction"| B
    B -->|"Full and Incremental Loads"| C
    C --> D
    D --> E
    E --> F
    F --> G

    G --> H
    G --> I
    G --> J
    G --> K
    G --> L
    G --> M

    H --> N
    I --> N
    J --> N
    K --> N
    L --> N
    M --> N
```


### Architecture Components

#### A. Source Database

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

#### B. Python ETL Pipeline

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

#### C. Data Warehouse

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

#### D. Data Transformation

Technology: dbt Core with the PostgreSQL adapter.

dbt transforms the raw staging data into analytical models through three logical layers:

##### i. Staging Layer

Cleans and standardizes the seven source tables, applying consistent naming conventions, data type handling, and data quality rules.

##### ii. Intermediate Layer

Combines related datasets and performs business calculations.

Examples include:

- Enriched order items
- Customer order summaries
- Monthly sales performance

##### iii. Marts Layer

Creates analytical tables using a dimensional data model.

**Incremental Processing**

The `analytics.fact_sales` model uses dbt incremental materialization to process new and updated order item records without rebuilding the entire fact table on every execution.

The incremental implementation uses:

- **Materialization:** `incremental`
- **Unique Key:** `order_item_id`
- **Incremental Strategy:** `delete+insert`
- **Incremental Watermark:** `updated_at`

During incremental execution, the model identifies records whose `updated_at` timestamps are greater than or equal to the latest eligible timestamp already stored in the fact table.

A timestamp boundary also excludes records with future-dated `updated_at` values to prevent invalid timestamps from entering the analytical model.

The implementation was validated through a practical test:

1. An existing staging record was modified by changing its quantity from 1 to 2.
2. The `fact_sales` model was executed incrementally.
3. The existing fact record was successfully replaced with the updated record.
4. A full refresh confirmed that future-dated records were excluded.
5. A subsequent incremental execution successfully processed one updated record.

Final validation confirmed:

- Total fact records: 3,636.
- Unique order item records: 3,636.
- Future-dated records: 0.
- Duplicate order item records: 0.

This demonstrates that the incremental model can process updates while maintaining record uniqueness and excluding future-dated records.

**Limitation:** The timestamp-based incremental strategy relies on the `updated_at` value to identify new and modified records. Records arriving late with timestamps older than the existing watermark may not be captured during subsequent incremental runs.

**Fact tables**

- `analytics.fact_sales` – Stores sales transactions at the order-item grain.
- `analytics.fact_payments` – Stores individual payment transactions at the payment grain.

**Dimension tables**

- `analytics.dim_customers`
- `analytics.dim_products`
- `analytics.dim_categories`
- `analytics.dim_dates`

The fact tables connect to relevant dimensions through surrogate keys where applicable.


#### E. Data Warehouse Design

The analytical warehouse follows a dimensional modelling approach using a star-schema design.

It contains two fact tables representing separate business processes.

**Sales fact table**

`analytics.fact_sales`

Grain: One record per order item (individual product line).

Connected dimensions:

- `analytics.dim_customers`
- `analytics.dim_products`
- `analytics.dim_categories`
- `analytics.dim_dates`

**Payments fact table**

`analytics.fact_payments`

Grain: One record per payment transaction.

This table supports payment performance analysis, including payment success rates by payment method.

Separating sales and payment transactions, prevents different business processes from being incorrectly combined into a single fact table.

#### F. SQL Analytics

SQL is used to extract business insights from the analytical warehouse.

Five analytical queries were developed:

1. Monthly revenue and revenue growth.
2. Top five products per category.
3. Customer lifetime value and segmentation.
4. Payment success rate by payment method.
5. New versus returning customers by month.

#### G. Data Quality and Testing

Data quality is maintained through validation checks during extraction, loading, and transformation.

The project implements:

- Primary key and uniqueness validation.
- Null value checks.
- Duplicate record detection.
- Referential integrity checks.
- Accepted-value validation.
- dbt schema tests, including `unique`, `not_null`, `relationships`, and `accepted_values`.

A total of 34 dbt data tests are implemented to validate the analytical models.

Source data quality findings, including future `updated_at` timestamps identified in the `shop.order_items` table, are documented in `docs/data_quality.md`.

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


## 5. Expected Business Value

The platform helps retail business stakeholders:

- Monitor monthly revenue performance.
- Identify high-performing products and categories.
- Understand customer purchasing behaviour.
- Identify high-value customers.
- Evaluate payment method performance.
- Monitor customer acquisition and retention.

## 6. Conclusion

The Online Retail Data Platform demonstrates an end-to-end data engineering workflow, covering data extraction, loading, transformation, data quality validation, dimensional modelling, and business analytics.