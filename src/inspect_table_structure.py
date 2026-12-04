from sqlalchemy import text
from database import get_source_engine

# Connect to Supabase
engine = get_source_engine()

try:
    with engine.connect() as connection:

        query = text("""
            SELECT
                table_name,
                column_name,
                data_type,
                is_nullable
            FROM information_schema.columns
            WHERE table_schema = 'shop'
            ORDER BY table_name, ordinal_position;
        """)

        result = connection.execute(query)

        current_table = None

        for row in result:

            if current_table != row.table_name:
                current_table = row.table_name
                print(f"\nTABLE: {current_table}")
                print("-" * 50)

            print(
                f"Column: {row.column_name} | "
                f"Type: {row.data_type} | "
                f"Nullable: {row.is_nullable}"
            )

except Exception as error:
    print("Inspection failed!")
    print(error)

finally:
    engine.dispose()