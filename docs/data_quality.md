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

## 3. dbt Data Quality Tests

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

## 4. Overall Validation Summary

The project applies data quality checks at both the extraction and transformation stages.

Future-dated source timestamps are handled through a controlled incremental extraction cutoff, while dbt tests validate the integrity and consistency of the analytical warehouse.

The latest dbt test execution completed successfully with all 34 tests passing.