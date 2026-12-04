from sqlalchemy import text
from database import get_source_engine

engine = get_source_engine()

try:
    with engine.connect() as connection:

        query = text("""
            SELECT
                table_name,
                constraint_name,
                constraint_type
            FROM information_schema.table_constraints
            WHERE table_schema = 'shop'
            ORDER BY table_name;
        """)

        result = connection.execute(query)

        rows = result.fetchall()

        if rows:
            for row in rows:
                print(
                    f"Table: {row.table_name} | "
                    f"Constraint: {row.constraint_name} | "
                    f"Type: {row.constraint_type}"
                )
        else:
            print("No declared constraints found in the shop schema.")

except Exception as error:
    print("Inspection failed!")
    print(error)

finally:
    engine.dispose()