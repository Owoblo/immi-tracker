import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db
from data_pipeline.ircc_processing_times import IRCCProcessingTimesIngester
from data_pipeline.job_vacancies import JobVacanciesIngester
from data_pipeline.landings_monthly import LandingsIngester
from data_pipeline.compute_metrics import MetricsComputer


# Test database
TEST_DATABASE_URL = "sqlite:///./test_api.db"

@pytest.fixture(scope="module")
def test_db():
    """Create test database with sample data"""
    engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)

    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()

    # Load sample data
    IRCCProcessingTimesIngester().ingest(db)
    JobVacanciesIngester().ingest(db)
    LandingsIngester().ingest(db)
    MetricsComputer().ingest(db)

    yield db

    db.close()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="module")
def client(test_db):
    """Create test client"""
    def override_get_db():
        try:
            yield test_db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    return TestClient(app)


def test_root_endpoint(client):
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "name" in data
    assert "version" in data


def test_health_check(client):
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_system_status(client):
    """Test system status endpoint"""
    response = client.get("/api/status")
    assert response.status_code == 200
    data = response.json()
    assert "database_status" in data
    assert "total_records" in data
    assert "data_sources" in data


def test_processing_times_endpoint(client):
    """Test processing times API"""
    response = client.get("/api/ircc/processing-times")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)

    if len(data) > 0:
        item = data[0]
        assert "program" in item
        assert "median_processing_days" in item


def test_processing_times_filtered(client):
    """Test processing times with filters"""
    response = client.get("/api/ircc/processing-times?program=work_permit&from=2024-01-01&to=2025-01-01")
    assert response.status_code == 200
    data = response.json()

    # All results should be for work_permit
    for item in data:
        assert item["program"] == "work_permit"


def test_backlog_endpoint(client):
    """Test backlog API"""
    response = client.get("/api/ircc/backlog")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_shortage_matrix_endpoint(client):
    """Test shortage matrix API"""
    response = client.get("/api/shortage-matrix?month=2024-09")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)

    if len(data) > 0:
        item = data[0]
        assert "province" in item
        assert "noc_group" in item
        assert "shortage_ratio" in item


def test_province_rankings_endpoint(client):
    """Test province rankings API"""
    response = client.get("/api/province-rankings?month=2024-09&limit=5")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) <= 5

    if len(data) > 0:
        item = data[0]
        assert "rank" in item
        assert "province" in item
        assert "need_score" in item


def test_metadata_provinces(client):
    """Test provinces metadata"""
    response = client.get("/api/metadata/provinces")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0

    item = data[0]
    assert "province_code" in item
    assert "province_name" in item


def test_metadata_noc_groups(client):
    """Test NOC groups metadata"""
    response = client.get("/api/metadata/noc-groups")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_metadata_programs(client):
    """Test programs metadata"""
    response = client.get("/api/metadata/programs")
    assert response.status_code == 200
    data = response.json()
    assert "programs" in data
    assert len(data["programs"]) > 0


def test_export_csv(client):
    """Test CSV export"""
    response = client.get("/api/export?view=processing-times&format=csv&from=2024-01&to=2024-12")
    assert response.status_code == 200
    assert "text/csv" in response.headers["content-type"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
