from sqlalchemy import text
from database import get_source_engine

engine = get_source_engine()

# Candidate primary keys for the seven source tables
tables = [
    {"table": "addresses", "key": "address_id"},
    {"table": "categories", "key": "category_id"},
    {"table": "customers", "key": "customer_id"},
    {"table": "order_items", "key": "order_item_id"},
    {"table": "orders", "key": "order_id"},
    {"table": "payments", "key": "payment_id"},
    {"table": "products", "key": "product_id"}
]

try:
    with engine.connect() as connection:

        print("PRIMARY KEY VALIDATION REPORT")
        print("=" * 60)

        total_passed = 0
        total_failed = 0

        for item in tables:

            table = item["table"]
            key = item["key"]

            query = text(f"""
                SELECT
                    COUNT(*) AS total_records,
                    COUNT(*) FILTER (
                        WHERE "{key}" IS NULL
                    ) AS null_keys,
                    COUNT(DISTINCT "{key}") AS unique_keys
                FROM shop."{table}";
            """)

            result = connection.execute(query).one()

            total_records = result.total_records
            null_keys = result.null_keys
            unique_keys = result.unique_keys

            duplicate_keys = (
                total_records - null_keys - unique_keys
            )

            print(f"\nTable: {table}")
            print(f"Candidate key: {key}")
            print(f"Total records: {total_records}")
            print(f"Null keys: {null_keys}")
            print(f"Duplicate key occurrences: {duplicate_keys}")

            if null_keys == 0 and duplicate_keys == 0:
                print("PASS: Candidate key is unique and not null.")
                total_passed += 1
            else:
                print("FAIL: Candidate key has data quality issues.")
                total_failed += 1

        print("\n" + "=" * 60)
        print("FINAL SUMMARY")
        print("=" * 60)
        print(f"Total tables: {len(tables)}")
        print(f"Passed: {total_passed}")
        print(f"Failed: {total_failed}")

except Exception as error:
    print("Validation failed!")
    print(error)

finally:
    engine.dispose()