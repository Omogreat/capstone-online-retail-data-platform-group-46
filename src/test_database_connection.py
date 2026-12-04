import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

# Load environment variables
load_dotenv()

# Collect database credentials
connection_url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("TARGET_DB_USER"),
    password=os.getenv("TARGET_DB_PASSWORD"),
    host=os.getenv("TARGET_DB_HOST"),
    port=int(os.getenv("TARGET_DB_PORT")),
    database=os.getenv("TARGET_DB_NAME")
)

# Create database connection
engine = create_engine(connection_url)

try:
    with engine.connect() as connection:
        result = connection.execute(text("SELECT version();"))
        print("Connection successful!")
        print("PostgreSQL version:")
        print(result.fetchone()[0])

except Exception as error:
    print("Connection failed!")
    print(error)

finally:
    engine.dispose()