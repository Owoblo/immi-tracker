from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import logging
import random
from app.models import JobVacancy
from data_pipeline.base_ingester import BaseIngester

logger = logging.getLogger(__name__)


class JobVacanciesIngester(BaseIngester):
    """
    Ingests job vacancy data from StatsCan JVWS

    NOTE: Sample implementation with mock data.
    Real source: Statistics Canada Job Vacancy and Wage Survey (JVWS)
    Table: 14-10-0325-01 (Job vacancies, payroll employees, job vacancy rate)
    API: https://www150.statcan.gc.ca/t1/wds/rest/
    """

    def __init__(self):
        super().__init__("job_vacancies")
        self.provinces = ["AB", "BC", "MB", "NB", "NL", "NS", "ON", "PE", "QC", "SK"]
        self.noc_groups = ["72", "13", "31", "63", "21", "62", "73", "41"]  # Sample NOC 2-digit codes

    def generate_sample_data(self) -> list:
        """Generate sample job vacancy data"""
        data = []

        # Generate data for last 24 months
        end_month = datetime.now()
        start_month = end_month - timedelta(days=730)

        current = start_month
        while current <= end_month:
            year_month = current.strftime("%Y-%m")

            for province in self.provinces:
                for noc_group in self.noc_groups:
                    # Base vacancy counts by province and NOC
                    province_multiplier = {
                        "ON": 2.5,
                        "BC": 1.5,
                        "QC": 1.3,
                        "AB": 1.2,
                        "MB": 0.5,
                        "SK": 0.4,
                        "NS": 0.3,
                        "NB": 0.3,
                        "NL": 0.2,
                        "PE": 0.1
                    }.get(province, 0.5)

                    base_vacancies = random.randint(500, 2000)
                    vacancies = int(base_vacancies * province_multiplier * random.uniform(0.8, 1.3))

                    # Simulate average salary
                    avg_salary = random.uniform(45000, 85000)

                    # Vacancy rate (percentage)
                    vacancy_rate = random.uniform(2.5, 5.5)

                    data.append({
                        "year_month": year_month,
                        "province": province,
                        "noc_group": noc_group,
                        "industry": None,  # Could add NAICS industry codes
                        "vacancies_count": max(0, vacancies),
                        "avg_posted_salary": round(avg_salary, 2),
                        "vacancy_rate": round(vacancy_rate, 2)
                    })

            # Move to next month
            if current.month == 12:
                current = current.replace(year=current.year + 1, month=1)
            else:
                current = current.replace(month=current.month + 1)

        return data

    def ingest(self, db: Session) -> int:
        """Ingest job vacancy data"""

        data = self.generate_sample_data()
        rows_inserted = 0

        for item in data:
            try:
                existing = db.query(JobVacancy).filter(
                    JobVacancy.year_month == item["year_month"],
                    JobVacancy.province == item["province"],
                    JobVacancy.noc_group == item["noc_group"],
                    JobVacancy.industry.is_(None)
                ).first()

                if existing:
                    for key, value in item.items():
                        setattr(existing, key, value)
                else:
                    record = JobVacancy(**item)
                    db.add(record)

                rows_inserted += 1

            except Exception as e:
                logger.error(f"Error inserting vacancy record: {e}")
                continue

        db.commit()
        return rows_inserted


    def fetch_statcan_jvws(self) -> list:
        """
        Placeholder for actual StatsCan API fetching

        Implementation notes:
        - Use StatsCan Web Data Service REST API
        - Table 14-10-0325-01 for job vacancies
        - Parse JSON response and normalize
        """
        # Example endpoint:
        # url = "https://www150.statcan.gc.ca/t1/wds/rest/getDataFromCubePidCoordAndLatestNPeriods"

        raise NotImplementedError(
            "Production implementation required. "
            "Use StatsCan API with table 14-10-0325-01"
        )
