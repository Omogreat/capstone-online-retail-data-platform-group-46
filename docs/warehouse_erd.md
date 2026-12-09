# Data Warehouse Entity Relationship Diagram

## 1. Overview

The analytical warehouse follows a star-schema design, with two fact tables: `analytics.fact_sales` and `analytics.fact_payments`.

The central sales fact table, `analytics.fact_sales`, connects to four dimension tables: `analytics.dim_customers`, `analytics.dim_products`, `analytics.dim_categories`, and `analytics.dim_dates`.

The `analytics.fact_payments` table stores payment transaction details associated with retail orders.

## 2. Visual Star Schema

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
`FACT_SALES` forms the central sales star schema with four dimension tables. `FACT_PAYMENTS` is a separate fact table that stores payment transaction details.

## 3. Fact Tables

### analytics.fact_sales

| Column | Description |
|---|---|
| sales_key | Surrogate identifier for a sales record |
| order_item_id | Original order item identifier |
| order_id | Original order identifier |
| customer_key | Customer dimension key |
| product_key | Product dimension key |
| category_key | Category dimension key |
| date_key | Date dimension key |
| quantity | Quantity purchased |
| unit_price | Price per unit |
| discount_pct | Discount percentage |
| gross_amount | Sales before discounts |
| discount_amount | Discount value |
| net_sales_amount | Sales after discounts |
| order_status | Order status |
| updated_at | Last source update timestamp |

### analytics.fact_payments

Stores payment transaction details associated with retail orders.

| Column | Description |
|---|---|
| payment_id | Original payment transaction identifier and primary key |
| order_id | Associated order identifier |
| payment_method | Payment method used |
| payment_status | Payment transaction status |
| amount | Payment amount |
| transaction_ref | Payment transaction reference |
| paid_at | Payment timestamp |
| created_at | Record creation timestamp |
| updated_at | Last record update timestamp |

## 4. Dimension Tables

### analytics.dim_customers

Contains customer profile information.

Primary analytical key: `customer_key`

Business identifier: `customer_id`

### analytics.dim_products

Contains product information and pricing.

Primary analytical key: `product_key`

Business identifier: `product_id`

### analytics.dim_categories

Contains product category information.

Primary analytical key: `category_key`

Business identifier: `category_id`

### analytics.dim_dates

Contains calendar attributes used for time-based analysis.

Primary analytical key: `date_key`

Business date: `date_day`

## 5. Relationships

| Fact Table Column | Dimension Table Column | Relationship |
|---|---|---|
| customer_key | dim_customers.customer_key | Many-to-One |
| product_key | dim_products.product_key | Many-to-One |
| category_key | dim_categories.category_key | Many-to-One |
| date_key | dim_dates.date_key | Many-to-One |

The relationships above describe the sales star schema. `fact_payments` retains its original `order_id` to associate payment transactions with retail orders.

## 6. Grain of the Fact Tables

### analytics.fact_sales

The grain of `fact_sales` is one record per order item.

Each row represents an individual product line within a retail order.

The `order_item_id` identifies the original order item, while `sales_key` provides its surrogate identifier.

### analytics.fact_payments

The grain of `fact_payments` is one record per payment transaction.

Each row represents an individual payment transaction associated with an order.

The `payment_id` uniquely identifies each payment record.

## 7. Benefits of the Warehouse Design

- Simplifies analytical queries and reporting.
- Separates measurable business events from descriptive information.
- Supports sales analysis across customers, products, categories, and dates.
- Supports payment analysis by payment method, status, and transaction amount.
- Organizes analytical data into clearly defined fact and dimension tables.
- Provides a foundation for business intelligence and reporting.
