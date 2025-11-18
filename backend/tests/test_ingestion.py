import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.models import IRCCProcessingTime, JobVacancy, LandingMonthly, DerivedMetric
from data_pipeline.ircc_processing_times import IRCCProcessingTimesIngester
from data_pipeline.job_vacancies import JobVacanciesIngester
from data_pipeline.landings_monthly import LandingsIngester
from data_pipeline.compute_metrics import MetricsComputer


# Test database setup
TEST_DATABASE_URL = "sqlite:///./test.db"

@pytest.fixture(scope="function")
def test_db():
    """Create a test database"""
    engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)

    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()

    yield db

    db.close()
    Base.metadata.drop_all(bind=engine)


def test_processing_times_ingestion(test_db):
    """Test IRCC processing times ingestion"""
    ingester = IRCCProcessingTimesIngester()
    rows = ingester.ingest(test_db)

    assert rows > 0, "Should insert processing time records"

    # Verify data was inserted
    count = test_db.query(IRCCProcessingTime).count()
    assert count > 0, "Database should contain processing time records"

    # Check data structure
    sample = test_db.query(IRCCProcessingTime).first()
    assert sample.program is not None
    assert sample.median_processing_days is not None
    assert sample.service_standard_days is not None


def test_job_vacancies_ingestion(test_db):
    """Test job vacancies ingestion"""
    ingester = JobVacanciesIngester()
    rows = ingester.ingest(test_db)

    assert rows > 0, "Should insert vacancy records"

    count = test_db.query(JobVacancy).count()
    assert count > 0, "Database should contain vacancy records"

    # Verify province and NOC data
    sample = test_db.query(JobVacancy).first()
    assert sample.province is not None
    assert sample.noc_group is not None
    assert sample.vacancies_count >= 0


def test_landings_ingestion(test_db):
    """Test landings ingestion"""
    ingester = LandingsIngester()
    rows = ingester.ingest(test_db)

    assert rows > 0, "Should insert landing records"

    count = test_db.query(LandingMonthly).count()
    assert count > 0, "Database should contain landing records"

    sample = test_db.query(LandingMonthly).first()
    assert sample.province is not None
    assert sample.landing_type is not None
    assert sample.count >= 0


def test_metrics_computation(test_db):
    """Test derived metrics computation"""
    # First insert some base data
    vacancy_ingester = JobVacanciesIngester()
    vacancy_ingester.ingest(test_db)

    landing_ingester = LandingsIngester()
    landing_ingester.ingest(test_db)

    # Now compute metrics
    metrics_computer = MetricsComputer()
    rows = metrics_computer.ingest(test_db)

    assert rows > 0, "Should compute derived metrics"

    count = test_db.query(DerivedMetric).count()
    assert count > 0, "Database should contain derived metrics"

    # Verify computed fields
    sample = test_db.query(DerivedMetric).filter(
        DerivedMetric.shortage_ratio.isnot(None)
    ).first()

    if sample:
        assert sample.vacancies_count >= 0
        assert sample.immigrants_landed_count >= 0
        assert sample.shortage_ratio is not None


def test_data_integrity(test_db):
    """Test data integrity and constraints"""
    # Run full pipeline
    IRCCProcessingTimesIngester().ingest(test_db)
    JobVacanciesIngester().ingest(test_db)
    LandingsIngester().ingest(test_db)
    MetricsComputer().ingest(test_db)

    # Check for no NULL violations in key fields
    processing = test_db.query(IRCCProcessingTime).filter(
        IRCCProcessingTime.program.is_(None)
    ).count()
    assert processing == 0, "No processing time records should have NULL program"

    vacancies = test_db.query(JobVacancy).filter(
        JobVacancy.province.is_(None)
    ).count()
    assert vacancies == 0, "No vacancy records should have NULL province"

    # Check date formats
    landing = test_db.query(LandingMonthly).first()
    if landing:
        assert len(landing.year_month) == 7, "year_month should be YYYY-MM format"
        assert '-' in landing.year_month


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
