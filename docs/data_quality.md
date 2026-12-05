# Data Quality Findings

## 1. Future Updated Timestamps

During source database inspection, 15 records in the `shop.order_items` table were found with future `updated_at` timestamps.

- Source database current time: December 3, 2026
- Future timestamp: December 13, 2026
- Affected records: 15
- Affected order IDs: 250, 500, 750, 1000, 1250, 1500

All 15 records share the same future timestamp.

### Impact

Using the maximum `updated_at` value directly as an incremental extraction watermark could cause newer records to be missed temporarily.

### Proposed handling

The extraction pipeline will use the source database current time as an upper boundary when selecting records for incremental loads.

The source data will not be modified.