import logging
import time
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from data_pipeline.orchestrator import run_all_pipelines
from app.config import settings

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def scheduled_job():
    """Job to run on schedule"""
    logger.info("=" * 70)
    logger.info(f"Scheduled data update started at {datetime.now()}")
    logger.info("=" * 70)

    try:
        results = run_all_pipelines()

        # Log summary
        successful = sum(1 for r in results if r["status"] == "success")
        total = len(results)

        logger.info(f"\nScheduled update complete: {successful}/{total} pipelines successful")

    except Exception as e:
        logger.error(f"Scheduled job failed: {e}", exc_info=True)

    logger.info("=" * 70)


def main():
    """Main scheduler entry point"""

    logger.info("Immigration Tracker Data Scheduler Starting...")
    logger.info(f"Schedule: {settings.update_schedule_cron}")

    scheduler = BlockingScheduler()

    # Parse cron expression (default: daily at 2 AM)
    # Format: minute hour day month day_of_week
    cron_parts = settings.update_schedule_cron.split()

    scheduler.add_job(
        scheduled_job,
        trigger=CronTrigger(
            minute=cron_parts[0] if len(cron_parts) > 0 else '0',
            hour=cron_parts[1] if len(cron_parts) > 1 else '2',
            day=cron_parts[2] if len(cron_parts) > 2 else '*',
            month=cron_parts[3] if len(cron_parts) > 3 else '*',
            day_of_week=cron_parts[4] if len(cron_parts) > 4 else '*'
        ),
        id='data_update',
        name='Daily Data Update',
        replace_existing=True
    )

    logger.info("Scheduler configured successfully")
    logger.info("Waiting for scheduled time...")

    # Run once immediately on startup for testing
    logger.info("\nRunning initial data load...")
    scheduled_job()

    # Start scheduler
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Scheduler stopped by user")
        scheduler.shutdown()


if __name__ == "__main__":
    main()
