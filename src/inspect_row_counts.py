from sqlalchemy import text
from database import get_source_engine

# Connect to Supabase
engine = get_source_engine()

# Our seven source tables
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

        print("SOURCE DATABASE RECORD COUNTS")
        print("=" * 40)

        for table in tables:

            query = text(
                f'SELECT COUNT(*) FROM shop."{table}"'
            )

            result = connection.execute(query)

            count = result.scalar()

            print(f"{table}: {count:,} records")

except Exception as error:
    print("Inspection failed!")
    print(error)

finally:
    engine.dispose()