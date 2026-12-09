# Data Warehouse Entity Relationship Diagram

## 1. Overview

The analytical warehouse follows a star-schema design.

The central fact table is `analytics.fact_sales`, which connects to four dimension tables.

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

## 3. Fact Table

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

## 6. Grain of the Fact Table

The grain of `fact_sales` is one record per order item.

Each row represents an individual product line within a retail order.

The `order_item_id` identifies the original order item, while `sales_key` provides its surrogate identifier.

## 7. Benefits of the Star Schema

- Simplifies analytical queries.
- Makes reporting easier.
- Separates measurable business events from descriptive information.
- Supports analysis across customers, products, categories, and dates.
- Improves the organization of analytical datasets.