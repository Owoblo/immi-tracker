from abc import ABC, abstractmethod
from sqlalchemy.orm import Session
from datetime import datetime
import logging
import time
import requests
from typing import Optional, Dict, Any
from app.database import SessionLocal
from app.models import SourceRun

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BaseIngester(ABC):
    """Base class for data ingestion pipelines"""

    def __init__(self, source_name: str, user_agent: str = "ImmiTracker/1.0"):
        self.source_name = source_name
        self.user_agent = user_agent
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": user_agent})
        self.delay_seconds = 2
        self.max_retries = 3

    def create_run(self, db: Session) -> SourceRun:
        """Create a new source run record"""
        run = SourceRun(
            source_name=self.source_name,
            run_started_at=datetime.utcnow(),
            status='running'
        )
        db.add(run)
        db.commit()
        db.refresh(run)
        return run

    def complete_run(self, db: Session, run: SourceRun, status: str, rows_fetched: Optional[int] = None, error: Optional[str] = None):
        """Mark a run as complete"""
        run.run_finished_at = datetime.utcnow()
        run.status = status
        run.rows_fetched = rows_fetched
        run.error_message = error
        db.commit()

    def fetch_with_retry(self, url: str, method: str = "GET", **kwargs) -> requests.Response:
        """Fetch URL with retry logic"""
        for attempt in range(self.max_retries):
            try:
                if method == "GET":
                    response = self.session.get(url, timeout=30, **kwargs)
                else:
                    response = self.session.post(url, timeout=30, **kwargs)

                response.raise_for_status()
                time.sleep(self.delay_seconds)  # Respectful delay
                return response

            except requests.RequestException as e:
                logger.warning(f"Attempt {attempt + 1} failed for {url}: {e}")
                if attempt == self.max_retries - 1:
                    raise
                time.sleep(self.delay_seconds * (attempt + 1))

    @abstractmethod
    def ingest(self, db: Session) -> int:
        """Ingest data - must be implemented by subclasses"""
        pass

    def run(self) -> Dict[str, Any]:
        """Execute the ingestion pipeline"""
        db = SessionLocal()
        run = None

        try:
            logger.info(f"Starting ingestion for {self.source_name}")
            run = self.create_run(db)

            rows_fetched = self.ingest(db)

            self.complete_run(db, run, 'success', rows_fetched)
            logger.info(f"Completed ingestion for {self.source_name}: {rows_fetched} rows")

            return {
                "source": self.source_name,
                "status": "success",
                "rows": rows_fetched
            }

        except Exception as e:
            logger.error(f"Error in {self.source_name} ingestion: {e}", exc_info=True)
            if run:
                self.complete_run(db, run, 'failed', error=str(e))

            return {
                "source": self.source_name,
                "status": "failed",
                "error": str(e)
            }

        finally:
            db.close()
