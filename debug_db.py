import os

from sqlalchemy import create_engine, inspect, text

from app.database import Base, initialize_database

# Force the DATABASE_URL to what we expect if not set
if not os.getenv("DATABASE_URL"):
    print("DATABASE_URL not set, using default")
    os.environ["DATABASE_URL"] = "mysql+pymysql://user:password@localhost/db"

DATABASE_URL = os.environ["DATABASE_URL"]
print(f"Connecting to: {DATABASE_URL}")

engine = create_engine(DATABASE_URL)


def check_db():
    print("--- Checking Database Connection ---")
    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            print("Connection successful! SELECT 1 result:", result.scalar())
    except Exception as e:
        print(f"Connection FAILED: {e}")
        return

    print("--- Checking Existing Tables ---")
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    print(f"Existing tables in DB: {tables}")

    print("--- Running initialize_database() ---")
    try:
        initialize_database()
        print("initialize_database() completed.")
    except Exception as e:
        print(f"initialize_database() FAILED: {e}")

    print("--- Checking Tables After Initialization ---")
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    print(f"Tables in DB now: {tables}")

    print("--- Checking Metadata ---")
    print(f"Metadata tables: {Base.metadata.tables.keys()}")


if __name__ == "__main__":
    check_db()
