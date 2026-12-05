import logging
import pandas as pd

from tenacity import (
    retry,
    stop_after_attempt,
    wait_fixed,
    before_sleep_log
)

from sqlalchemy import text
from database import get_source_engine, get_target_engine


# --------------------------------------------------
# CONFIGURATION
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
# LOGGING CONFIGURATION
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
# RETRY CONFIGURATION
# --------------------------------------------------

def retry_database_operation(function):
    return retry(
        stop=stop_after_attempt(3),
        wait=wait_fixed(2),
        before_sleep=before_sleep_log(logger, logging.WARNING),
        reraise=True
    )(function)


# --------------------------------------------------
# WATERMARK FUNCTIONS
# --------------------------------------------------

@retry_database_operation
def get_watermark(table_name, target_engine):

    query = text("""
        SELECT last_watermark
        FROM etl_control.watermarks
        WHERE table_name = :table_name
    """)

    with target_engine.connect() as connection:
        result = connection.execute(
            query,
            {"table_name": table_name}
        ).scalar()

    if result is None:
        raise ValueError(
            f"No watermark found for table: {table_name}"
        )

    return result


@retry_database_operation
def update_watermark(table_name, cutoff, target_engine):

    query = text("""
        UPDATE etl_control.watermarks
        SET
            last_watermark = :cutoff,
            updated_at = CURRENT_TIMESTAMP
        WHERE table_name = :table_name
    """)

    with target_engine.begin() as connection:
        connection.execute(
            query,
            {
                "cutoff": cutoff,
                "table_name": table_name
            }
        )


# --------------------------------------------------
# DATA LOADING FUNCTION
# --------------------------------------------------

@retry_database_operation
def upsert_data(
    dataframe,
    table_name,
    primary_key,
    target_engine
):

    if dataframe.empty:
        return

    dataframe = dataframe.astype(object).where(
        pd.notna(dataframe),
        None
    )

    columns = list(dataframe.columns)

    column_names = ", ".join(
        f'"{column}"' for column in columns
    )

    placeholders = ", ".join(
        f":{column}" for column in columns
    )

    update_columns = [
        column for column in columns
        if column != primary_key
    ]

    update_clause = ", ".join(
        f'"{column}" = EXCLUDED."{column}"'
        for column in update_columns
    )

    query = text(f"""
        INSERT INTO staging."{table_name}" ({column_names})
        VALUES ({placeholders})
        ON CONFLICT ("{primary_key}")
        DO UPDATE SET {update_clause}
    """)

    records = dataframe.to_dict(orient="records")

    with target_engine.begin() as connection:
        connection.execute(query, records)


# --------------------------------------------------
# TABLE EXTRACTION AND LOADING
# --------------------------------------------------

def load_table(
    table_name,
    primary_key,
    source_engine,
    target_engine
):

    logger.info(f"Starting table: {table_name}")

    last_watermark = get_watermark(
        table_name,
        target_engine
    )

    # Obtain the source database's current time.
    cutoff_query = text("SELECT CURRENT_TIMESTAMP")

    @retry_database_operation
    def get_source_cutoff():
        with source_engine.connect() as connection:
            return connection.execute(
                cutoff_query
            ).scalar()

    cutoff = get_source_cutoff()

    logger.info(
        f"{table_name}: Last watermark = {last_watermark}"
    )

    logger.info(
        f"{table_name}: Extraction cutoff = {cutoff}"
    )

    query = text(f"""
        SELECT *
        FROM shop."{table_name}"
        WHERE updated_at > :last_watermark
          AND updated_at <= :cutoff
        ORDER BY updated_at
    """)



    @retry_database_operation
    def extract_and_load_chunks():

        total_loaded = 0
        current_chunk = 0

        for chunk in pd.read_sql_query(
            query,
            source_engine,
            params={
                "last_watermark": last_watermark,
                "cutoff": cutoff
            },
            chunksize=CHUNK_SIZE
        ):

            if chunk.empty:
                continue

            current_chunk += 1

            upsert_data(
                chunk,
                table_name,
                primary_key,
                target_engine
            )

            records_loaded = len(chunk)
            total_loaded += records_loaded

            logger.info(
                f"{table_name}: Chunk {current_chunk} "
                f"loaded ({records_loaded} records)."
            )

        return total_loaded

    total_records = extract_and_load_chunks()



    # Advance watermark only after successful loading.
    update_watermark(
        table_name,
        cutoff,
        target_engine
    )

    logger.info(
        f"Completed {table_name}: "
        f"{total_records} records processed."
    )

    return total_records


# --------------------------------------------------
# MAIN ETL PIPELINE
# --------------------------------------------------

def run_pipeline():

    source_engine = get_source_engine()
    target_engine = get_target_engine()

    total_records = 0

    try:

        logger.info("=" * 60)
        logger.info("RETAIL DATA ETL PIPELINE STARTED")
        logger.info("=" * 60)

        for table_name, primary_key in TABLES.items():

            records = load_table(
                table_name,
                primary_key,
                source_engine,
                target_engine
            )

            total_records += records

        logger.info("=" * 60)
        logger.info(
            f"ETL PIPELINE COMPLETED SUCCESSFULLY. "
            f"TOTAL RECORDS: {total_records}"
        )
        logger.info("=" * 60)

    except Exception:

        logger.exception("ETL PIPELINE FAILED.")

        raise

    finally:

        source_engine.dispose()
        target_engine.dispose()


# --------------------------------------------------
# EXECUTION
# --------------------------------------------------

if __name__ == "__main__":
    run_pipeline()