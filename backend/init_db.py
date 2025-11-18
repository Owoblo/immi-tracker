"""
Database initialization script for production deployment

This script:
1. Waits for the database to be ready
2. Runs the SQL migrations
3. Optionally loads initial data
"""

import psycopg2
import time
import os
import logging
from sqlalchemy import text
from app.database import engine
from app.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def wait_for_db(max_retries=30, delay=2):
    """Wait for database to be ready"""
    logger.info("Waiting for database to be ready...")

    retries = 0
    while retries < max_retries:
        try:
            # Try to connect
            conn = psycopg2.connect(settings.database_url)
            conn.close()
            logger.info("Database is ready!")
            return True
        except psycopg2.OperationalError as e:
            retries += 1
            logger.info(f"Database not ready yet (attempt {retries}/{max_retries}). Waiting {delay}s...")
            time.sleep(delay)

    logger.error("Database did not become ready in time")
    return False


def run_migrations():
    """Run SQL migrations from the migrations folder"""
    logger.info("Running database migrations...")

    migrations_dir = os.path.join(os.path.dirname(__file__), 'migrations')
    init_sql_path = os.path.join(migrations_dir, 'init.sql')

    if not os.path.exists(init_sql_path):
        logger.error(f"Migration file not found: {init_sql_path}")
        return False

    try:
        with open(init_sql_path, 'r') as f:
            sql_content = f.read()

        # Execute the SQL
        with engine.connect() as conn:
            # Split by semicolon and execute each statement
            statements = [s.strip() for s in sql_content.split(';') if s.strip()]

            for statement in statements:
                if statement:
                    logger.debug(f"Executing: {statement[:50]}...")
                    conn.execute(text(statement))
                    conn.commit()

        logger.info("Migrations completed successfully!")
        return True

    except Exception as e:
        logger.error(f"Error running migrations: {e}")
        return False


def load_initial_data():
    """Load initial sample data using the data pipeline"""
    logger.info("Loading initial data...")

    try:
        from data_pipeline.orchestrator import run_all_pipelines

        results = run_all_pipelines()

        total_rows = sum(r.get('rows_fetched', 0) for r in results if r.get('status') == 'success')
        logger.info(f"Initial data loaded: {total_rows} total rows across all sources")

        return True

    except Exception as e:
        logger.error(f"Error loading initial data: {e}")
        return False


def main():
    """Main initialization function"""
    logger.info("Starting database initialization...")

    # Step 1: Wait for database
    if not wait_for_db():
        logger.error("Database initialization failed: database not available")
        exit(1)

    # Step 2: Run migrations
    if not run_migrations():
        logger.error("Database initialization failed: migrations failed")
        exit(1)

    # Step 3: Load initial data (optional - can be done separately)
    load_sample_data = os.environ.get('LOAD_SAMPLE_DATA', 'true').lower() == 'true'

    if load_sample_data:
        if not load_initial_data():
            logger.warning("Warning: Initial data loading failed, but continuing...")
    else:
        logger.info("Skipping initial data load (LOAD_SAMPLE_DATA=false)")

    logger.info("Database initialization completed successfully!")


if __name__ == "__main__":
    main()
