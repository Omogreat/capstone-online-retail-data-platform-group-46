# Data Quality Report

## 1. Future Updated Timestamps

During source database inspection on December 3, 2026, 15 records in the `shop.order_items` table were found with future `updated_at` timestamps.

- Source database current time at inspection: December 3, 2026
- Future timestamp: December 13, 2026
- Affected records: 15
- Affected order IDs: 250, 500, 750, 1000, 1250, 1500

All 15 records share the same future timestamp.

### Impact

Using the maximum `updated_at` value directly as an incremental extraction watermark could move the watermark into the future, potentially delaying the extraction of newer records.

### Handling

The extraction pipeline uses the source database's `CURRENT_TIMESTAMP` as an upper boundary for incremental extraction.

Records are selected only when their `updated_at` value is:

- Later than the previous extraction watermark.
- Earlier than or equal to the current extraction cutoff.

This prevents future-dated records from advancing the extraction watermark prematurely. They can be picked up by a later extraction when their timestamps fall within the eligible extraction window.

The source data is not modified.

## 2. Payment Data Validation

The `analytics.fact_payments` table was inspected to verify payment record integrity.

The following checks were performed:

| Validation | Result |
|---|---:|
| Total payment records | 1,583 |
| Unique payment IDs | 1,583 |
| Null payment IDs | 0 |
| Null order IDs | 0 |
| Negative payment amounts | 0 |

The results indicate that payment records have unique identifiers, required order references, and no negative payment amounts.

## 3. Order Status Standardization

During data quality inspection, two equivalent order status values were identified in the source orders data: `complete` and `completed`.

To maintain consistent status values across the warehouse, the `stg_orders` staging model was updated to standardize both values as `completed` using a SQL CASE expression.

### Handling

- Original values: `complete` and `completed`.
- Standardized value: `completed`.
- Combined records in staging before standardization: 959 orders.
- Records in `fact_sales` previously carrying the `complete` status: 175.

After updating the staging model, the downstream models were rebuilt and `fact_sales` was fully refreshed to apply the correction to existing records.

### Validation

A subsequent inspection of `analytics.fact_sales` confirmed that no records with the old `complete` status remained.

The total number of fact records remained unchanged at 3,636.

The original source data was not modified.

## 4. dbt Data Quality Tests

The dbt project includes automated data quality tests covering:

- **Uniqueness:** Ensures primary identifiers do not contain duplicates.
- **Not-null constraints:** Ensures required columns contain values.
- **Accepted values:** Ensures status columns contain recognized values.
- **Relationships:** Validates foreign-key relationships between the sales fact table and its dimension tables.

Latest test execution:

| Metric | Result |
|---|---:|
| Total tests | 34 |
| Passed | 34 |
| Failed | 0 |
| Warnings | 0 |
| Skipped | 0 |

All 34 dbt data quality tests passed successfully.

## 5. Overall Validation Summary

The project applies data quality checks at both the extraction and transformation stages.

Future-dated source timestamps are handled through a controlled incremental extraction cutoff. Payment records are inspected for identifier integrity and invalid amounts, while inconsistent order statuses are standardized during staging.

dbt tests validate the integrity and consistency of the analytical warehouse.

The latest dbt test execution completed successfully with all 34 tests passing.