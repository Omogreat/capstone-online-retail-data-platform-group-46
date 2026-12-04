from sqlalchemy import text
from database import get_source_engine

engine = get_source_engine()

tables = [
    "addresses",
    "categories",
    "customers",
    "order_items",
    "orders",
    "payments",
    "products"
]

try:
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT CURRENT_TIMESTAMP;")
        )

        print("SOURCE DATABASE CURRENT TIME:")
        print(result.scalar())
        print("=" * 60)
        print("UPDATED_AT COLUMN INSPECTION")
        print("=" * 60)

        for table in tables:

            query = text(f"""
                SELECT
                    MIN(updated_at) AS earliest_update,
                    MAX(updated_at) AS latest_update,
                    COUNT(*) FILTER (
                        WHERE updated_at IS NULL
                    ) AS null_updates
                FROM shop."{table}";
            """)

            result = connection.execute(query).one()

            print(f"\nTable: {table}")
            print(f"Earliest update: {result.earliest_update}")
            print(f"Latest update: {result.latest_update}")
            print(f"Missing update dates: {result.null_updates}")

            print("\nFUTURE UPDATED_AT RECORDS")
        print("=" * 60)

        query = text("""
            SELECT
                order_item_id,
                order_id,
                product_id,
                updated_at
            FROM shop.order_items
            WHERE updated_at > CURRENT_TIMESTAMP
            ORDER BY updated_at DESC;
        """)

        results = connection.execute(query)

        for row in results:
            print(row)

except Exception as error:
    print("Inspection failed!")
    print(error)

finally:
    engine.dispose()

           