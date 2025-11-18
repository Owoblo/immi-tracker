from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import logging
import random
from app.models import LandingMonthly
from data_pipeline.base_ingester import BaseIngester

logger = logging.getLogger(__name__)


class LandingsIngester(BaseIngester):
    """
    Ingests immigration landings data by province and type

    NOTE: Sample implementation with mock data.
    Real source: Open Canada - Permanent and Temporary Resident datasets
    URL: https://open.canada.ca/data/en/dataset/
    """

    def __init__(self):
        super().__init__("landings_monthly")
        self.provinces = ["AB", "BC", "MB", "NB", "NL", "NS", "ON", "PE", "QC", "SK"]
        self.landing_types = ["permanent", "work_permit", "student", "temporary"]

    def generate_sample_data(self) -> list:
        """Generate sample landings data"""
        data = []

        # Generate data for last 24 months
        end_month = datetime.now()
        start_month = end_month - timedelta(days=730)

        current = start_month
        while current <= end_month:
            year_month = current.strftime("%Y-%m")

            for province in self.provinces:
                for landing_type in self.landing_types:
                    # Base numbers by province size and type
                    base_counts = {
                        "ON": {"permanent": 8000, "work_permit": 12000, "student": 15000, "temporary": 5000},
                        "BC": {"permanent": 5000, "work_permit": 8000, "student": 10000, "temporary": 3000},
                        "QC": {"permanent": 4000, "work_permit": 6000, "student": 8000, "temporary": 2500},
                        "AB": {"permanent": 3000, "work_permit": 5000, "student": 6000, "temporary": 2000},
                        "MB": {"permanent": 1500, "work_permit": 2000, "student": 2500, "temporary": 800},
                        "SK": {"permanent": 1000, "work_permit": 1500, "student": 2000, "temporary": 600},
                        "NS": {"permanent": 800, "work_permit": 1200, "student": 1500, "temporary": 500},
                        "NB": {"permanent": 600, "work_permit": 900, "student": 1000, "temporary": 400},
                        "NL": {"permanent": 400, "work_permit": 600, "student": 800, "temporary": 300},
                        "PE": {"permanent": 200, "work_permit": 300, "student": 400, "temporary": 150},
                    }

                    base = base_counts.get(province, {"permanent": 500, "work_permit": 800, "student": 1000, "temporary": 300})[landing_type]

                    # Add seasonal variation and randomness
                    seasonal_factor = 1 + 0.2 * random.uniform(-1, 1)
                    count = int(base * seasonal_factor * random.uniform(0.8, 1.2))

                    data.append({
                        "year_month": year_month,
                        "landing_type": landing_type,
                        "province": province,
                        "country_of_origin": None,  # Aggregate
                        "count": max(0, count)
                    })

            # Move to next month
            if current.month == 12:
                current = current.replace(year=current.year + 1, month=1)
            else:
                current = current.replace(month=current.month + 1)

        return data

    def ingest(self, db: Session) -> int:
        """Ingest landings data"""

        data = self.generate_sample_data()
        rows_inserted = 0

        for item in data:
            try:
                existing = db.query(LandingMonthly).filter(
                    LandingMonthly.year_month == item["year_month"],
                    LandingMonthly.landing_type == item["landing_type"],
                    LandingMonthly.province == item["province"],
                    LandingMonthly.country_of_origin.is_(None)
                ).first()

                if existing:
                    for key, value in item.items():
                        setattr(existing, key, value)
                else:
                    record = LandingMonthly(**item)
                    db.add(record)

                rows_inserted += 1

            except Exception as e:
                logger.error(f"Error inserting landing record: {e}")
                continue

        db.commit()
        return rows_inserted
