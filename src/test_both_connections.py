from sqlalchemy import text
from database import get_source_engine, get_target_engine


def test_connection(name, engine):
    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT current_database();"))
            database_name = result.fetchone()[0]

            print(f"{name}: Connection successful!")
            print(f"Database: {database_name}\n")

    except Exception as error:
        print(f"{name}: Connection failed!")
        print(error, "\n")

    finally:
        engine.dispose()


# Test Supabase
source_engine = get_source_engine()
test_connection("Supabase Source", source_engine)

# Test Local PostgreSQL
target_engine = get_target_engine()
test_connection("Local Warehouse", target_engine)