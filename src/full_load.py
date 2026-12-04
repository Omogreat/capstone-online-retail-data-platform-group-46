import logging
import pandas as pd

from sqlalchemy import text
from database import get_source_engine, get_target_engine


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

TABLES = {
    "categories": "category_id",
    "customers": "customer_id",
    "addresses": "address_id",
    "products": "product_id",
    "orders": "order_id",
    "order_items": "order_item_id",
    "payments": "payment_id"
}

CHUNK_SIZE = 500


# --------------------------------------------------
# 2. LOGGING CONFIGURATION
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("logs/etl_pipeline.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# 3. UPSERT FUNCTION
# --------------------------------------------------

def upsert_data(dataframe, table_name, primary_key, target_engine):

    if dataframe.empty:
        logger.info(f"No records to load into {table_name}.")
        return

    # Convert Pandas missing values (NaN/NaT) into Python None.
    # PostgreSQL will interpret None as SQL NULL.
    dataframe = dataframe.astype(object).where(
        pd.notna(dataframe),
        None
    )

    columns = list(dataframe.columns)

    insert_columns = ", ".join(columns)
    placeholders = ", ".join(f":{column}" for column in columns)

    update_columns = [
        column for column in columns
        if column != primary_key
    ]

    update_statement = ", ".join(
        f"{column} = EXCLUDED.{column}"
        for column in update_columns
    )

    sql = text(f"""
        INSERT INTO staging.{table_name} ({insert_columns})
        VALUES ({placeholders})
        ON CONFLICT ({primary_key})
        DO UPDATE SET {update_statement};
    """)

    records = dataframe.to_dict(orient="records")

    with target_engine.begin() as connection:
        connection.execute(sql, records)


# --------------------------------------------------
# 4. TABLE EXTRACTION AND LOADING
# --------------------------------------------------

def load_table(table_name, primary_key, source_engine, target_engine):

    logger.info(f"Starting table: {table_name}")

    total_records = 0

    query = text(f"SELECT * FROM shop.{table_name}")

    with source_engine.connect() as source_connection:

        chunks = pd.read_sql_query(
            query,
            source_connection,
            chunksize=CHUNK_SIZE
        )

        for chunk_number, dataframe in enumerate(chunks, start=1):

            upsert_data(
                dataframe,
                table_name,
                primary_key,
                target_engine
            )

            total_records += len(dataframe)

            logger.info(
                f"{table_name}: chunk {chunk_number} loaded "
                f"({len(dataframe)} records)."
            )

    logger.info(
        f"Completed {table_name}: {total_records} records processed."
    )

    return total_records


# --------------------------------------------------
# 5. MAIN PIPELINE
# --------------------------------------------------

def run_pipeline():

    source_engine = get_source_engine()
    target_engine = get_target_engine()

    pipeline_results = {}

    try:

        logger.info("RETAIL DATA ETL PIPELINE STARTED")

        for table_name, primary_key in TABLES.items():

            records = load_table(
                table_name,
                primary_key,
                source_engine,
                target_engine
            )

            pipeline_results[table_name] = records

        logger.info("ETL PIPELINE COMPLETED SUCCESSFULLY")

        print("\nPIPELINE SUMMARY")
        print("=" * 40)

        for table_name, records in pipeline_results.items():
            print(f"{table_name}: {records} records processed")

        print("=" * 40)

        print(
            "Total records processed:",
            sum(pipeline_results.values())
        )

    except Exception:

        logger.exception("ETL PIPELINE FAILED")
        raise

    finally:

        source_engine.dispose()
        target_engine.dispose()


# --------------------------------------------------
# 6. SCRIPT ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":
    run_pipeline()