import pandas as pd
from sqlalchemy import text

from database import get_source_engine, get_target_engine


def load_categories():
    source_engine = get_source_engine()
    target_engine = get_target_engine()

    try:
        # 1. Extract categories from Supabase
        print("Extracting categories from Supabase...")

        with source_engine.connect() as source_connection:
            categories_df = pd.read_sql(
                text("SELECT * FROM shop.categories"),
                source_connection
            )

        print(f"Extracted {len(categories_df)} records.")

        # 2. Load categories into the local warehouse
        print("Loading categories into the warehouse...")

        columns = list(categories_df.columns)

        insert_columns = ", ".join(columns)
        placeholders = ", ".join(f":{column}" for column in columns)

        update_columns = [
            column for column in columns
            if column != "category_id"
        ]

        update_statement = ", ".join(
            f"{column} = EXCLUDED.{column}"
            for column in update_columns
        )

        sql = text(f"""
            INSERT INTO staging.categories ({insert_columns})
            VALUES ({placeholders})
            ON CONFLICT (category_id)
            DO UPDATE SET {update_statement};
        """)

        records = categories_df.to_dict(orient="records")

        with target_engine.begin() as target_connection:
            if records:
                target_connection.execute(sql, records)

        # 3. Verify the destination record count
        with target_engine.connect() as target_connection:
            result = target_connection.execute(
                text("SELECT COUNT(*) FROM staging.categories")
            )
            total_records = result.scalar()

        print("Categories loaded successfully!")
        print(f"Records processed: {len(categories_df)}")
        print(f"Records in staging.categories: {total_records}")

    except Exception as error:
        print("Categories loading failed!")
        print(error)
        raise

    finally:
        source_engine.dispose()
        target_engine.dispose()


if __name__ == "__main__":
    load_categories()