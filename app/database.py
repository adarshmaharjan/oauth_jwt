import logging
import os

import uvicorn
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import declarative_base, sessionmaker

logger = logging.getLogger(uvicorn.__name__)

DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://user:password@localhost/db")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


Base = declarative_base()


def initialize_database():
    # test db connection
    try:
        # Attempt to connect and execute a simple query
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        logger.info("Database connection successful!")
    except SQLAlchemyError as e:
        # Handle specific SQLAlchemy exceptions
        logger.error(f"Database connection failed: {e}")
    except Exception as e:
        # Handle other potential exceptions
        logger.error(f"An unexpected error occurred: {e}")

    # Import models to ensure they are registered with Base
    import app.users  # noqa: F401

    logger.info(f"Creating tables: {Base.metadata.tables.keys()}")
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
