import logging
from data_pipeline.ircc_processing_times import IRCCProcessingTimesIngester
from data_pipeline.ircc_inventory import IRCCInventoryIngester
from data_pipeline.landings_monthly import LandingsIngester
from data_pipeline.job_vacancies import JobVacanciesIngester
from data_pipeline.compute_metrics import MetricsComputer

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def run_all_pipelines():
    """
    Run all data ingestion pipelines in sequence

    Order matters:
    1. Ingest raw data (processing times, inventory, landings, vacancies)
    2. Compute derived metrics
    """

    logger.info("=" * 60)
    logger.info("Starting data pipeline orchestration")
    logger.info("=" * 60)

    pipelines = [
        IRCCProcessingTimesIngester(),
        IRCCInventoryIngester(),
        LandingsIngester(),
        JobVacanciesIngester(),
        MetricsComputer()  # Must run last
    ]

    results = []

    for pipeline in pipelines:
        logger.info(f"\nRunning: {pipeline.source_name}")
        logger.info("-" * 60)

        try:
            result = pipeline.run()
            results.append(result)

            if result["status"] == "success":
                logger.info(f"✓ Success: {result.get('rows', 0)} rows processed")
            else:
                logger.error(f"✗ Failed: {result.get('error', 'Unknown error')}")

        except Exception as e:
            logger.error(f"✗ Pipeline crashed: {e}", exc_info=True)
            results.append({
                "source": pipeline.source_name,
                "status": "crashed",
                "error": str(e)
            })

    logger.info("\n" + "=" * 60)
    logger.info("Pipeline orchestration complete")
    logger.info("=" * 60)

    # Summary
    total = len(results)
    successful = sum(1 for r in results if r["status"] == "success")
    failed = total - successful

    logger.info(f"\nSummary:")
    logger.info(f"  Total pipelines: {total}")
    logger.info(f"  Successful: {successful}")
    logger.info(f"  Failed: {failed}")

    for result in results:
        status_symbol = "✓" if result["status"] == "success" else "✗"
        logger.info(f"  {status_symbol} {result['source']}: {result['status']}")

    return results


if __name__ == "__main__":
    run_all_pipelines()
