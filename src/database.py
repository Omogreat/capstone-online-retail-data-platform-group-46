import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

# Load environment variables
load_dotenv()


def get_source_engine():
    """Connect to the Supabase source database."""

    connection_url = URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv("SOURCE_DB_USER"),
        password=os.getenv("SOURCE_DB_PASSWORD"),
        host=os.getenv("SOURCE_DB_HOST"),
        port=int(os.getenv("SOURCE_DB_PORT")),
        database=os.getenv("SOURCE_DB_NAME")
    )

    return create_engine(
        connection_url,
        connect_args={"sslmode": "require"},
        pool_pre_ping=True
    )


def get_target_engine():
    """Connect to the local PostgreSQL warehouse."""

    connection_url = URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv("TARGET_DB_USER"),
        password=os.getenv("TARGET_DB_PASSWORD"),
        host=os.getenv("TARGET_DB_HOST"),
        port=int(os.getenv("TARGET_DB_PORT")),
        database=os.getenv("TARGET_DB_NAME")
    )

    return create_engine(
        connection_url,
        pool_pre_ping=True
    )