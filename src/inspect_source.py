from sqlalchemy import text
from database import get_source_engine


# Connect to Supabase
engine = get_source_engine()

try:
    with engine.connect() as connection:

        # Find all tables in the shop schema
        query = text("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'shop'
            AND table_type = 'BASE TABLE'
            ORDER BY table_name;
        """)

        result = connection.execute(query)

        print("Tables found in Supabase:\n")

        for row in result:
            print(row[0])

except Exception as error:
    print("Inspection failed!")
    print(error)

finally:
    engine.dispose()