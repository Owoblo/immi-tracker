from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from datetime import datetime, timedelta
import logging
from app.models import DerivedMetric, JobVacancy, LandingMonthly, IRCCInventoryMonthly, IRCCProcessingTime
from data_pipeline.base_ingester import BaseIngester

logger = logging.getLogger(__name__)


class MetricsComputer(BaseIngester):
    """
    Computes derived metrics from raw data

    Calculates:
    - Shortage ratio (vacancies / newcomers)
    - Processing delay index
    - Vacancy growth rate
    - Aggregated province-level metrics
    """

    def __init__(self):
        super().__init__("derived_metrics_computation")

    def ingest(self, db: Session) -> int:
        """Compute derived metrics"""

        # Get unique year-months from vacancies and landings
        vacancy_months = db.query(JobVacancy.year_month).distinct().all()
        landing_months = db.query(LandingMonthly.year_month).distinct().all()

        all_months = set([vm[0] for vm in vacancy_months] + [lm[0] for lm in landing_months])

        rows_computed = 0

        for year_month in sorted(all_months):
            rows_computed += self.compute_month_metrics(db, year_month)

        db.commit()
        return rows_computed

    def compute_month_metrics(self, db: Session, year_month: str) -> int:
        """Compute metrics for a specific month"""

        rows = 0

        # Get all province-NOC combinations for this month
        vacancies = db.query(
            JobVacancy.province,
            JobVacancy.noc_group,
            func.sum(JobVacancy.vacancies_count).label('total_vacancies')
        ).filter(
            JobVacancy.year_month == year_month,
            JobVacancy.province.isnot(None),
            JobVacancy.noc_group.isnot(None)
        ).group_by(
            JobVacancy.province,
            JobVacancy.noc_group
        ).all()

        for province, noc_group, vacancy_count in vacancies:
            # Get newcomer count (work permits + permanent for relevant NOC)
            newcomers = db.query(
                func.sum(LandingMonthly.count).label('total')
            ).filter(
                LandingMonthly.year_month == year_month,
                LandingMonthly.province == province,
                LandingMonthly.landing_type.in_(['work_permit', 'permanent'])
            ).scalar() or 0

            # Apportion newcomers roughly by NOC (simplified - in reality, need occupation mapping)
            # For MVP, divide equally among NOC groups
            noc_count = db.query(func.count(func.distinct(JobVacancy.noc_group))).filter(
                JobVacancy.year_month == year_month,
                JobVacancy.province == province
            ).scalar() or 1

            newcomers_for_noc = newcomers // noc_count if noc_count > 0 else 0

            # Calculate shortage ratio
            shortage_ratio = round(vacancy_count / max(1, newcomers_for_noc), 2) if newcomers_for_noc > 0 else None

            # Get vacancy growth rate (compare to 12 months prior)
            prev_year_month = self.get_previous_year_month(year_month)
            prev_vacancies = db.query(
                func.sum(JobVacancy.vacancies_count)
            ).filter(
                JobVacancy.year_month == prev_year_month,
                JobVacancy.province == province,
                JobVacancy.noc_group == noc_group
            ).scalar() or 0

            if prev_vacancies > 0:
                growth_rate = round(((vacancy_count - prev_vacancies) / prev_vacancies) * 100, 2)
            else:
                growth_rate = None

            # Get backlog for this province
            backlog = db.query(
                func.sum(IRCCInventoryMonthly.applications_in_inventory)
            ).filter(
                IRCCInventoryMonthly.year_month == year_month,
                IRCCInventoryMonthly.program.in_(['work_permit', 'pnp', 'express_entry'])
            ).scalar() or 0

            # Get processing time
            proc_time = db.query(
                func.avg(IRCCProcessingTime.median_processing_days)
            ).filter(
                IRCCProcessingTime.source_date >= f"{year_month}-01",
                IRCCProcessingTime.source_date < self.get_next_month(year_month) + "-01",
                IRCCProcessingTime.program.in_(['work_permit', 'pnp'])
            ).scalar()

            median_proc = int(proc_time) if proc_time else None

            # Calculate processing delay index
            service_standard = 60  # Default for work permits
            delay_index = round(median_proc / service_standard, 2) if median_proc else None

            # Upsert derived metric
            existing = db.query(DerivedMetric).filter(
                DerivedMetric.year_month == year_month,
                DerivedMetric.province == province,
                DerivedMetric.noc_group == noc_group
            ).first()

            if existing:
                existing.immigrants_landed_count = newcomers_for_noc
                existing.vacancies_count = vacancy_count
                existing.shortage_ratio = shortage_ratio
                existing.vacancy_growth_rate = growth_rate
                existing.backlog_count = backlog
                existing.processing_time_median = median_proc
                existing.processing_delay_index = delay_index
                existing.computed_at = datetime.utcnow()
            else:
                metric = DerivedMetric(
                    year_month=year_month,
                    province=province,
                    noc_group=noc_group,
                    immigrants_landed_count=newcomers_for_noc,
                    vacancies_count=vacancy_count,
                    shortage_ratio=shortage_ratio,
                    vacancy_growth_rate=growth_rate,
                    backlog_count=backlog,
                    processing_time_median=median_proc,
                    processing_delay_index=delay_index
                )
                db.add(metric)

            rows += 1

        return rows

    def get_previous_year_month(self, year_month: str) -> str:
        """Get year-month string for 12 months prior"""
        year, month = map(int, year_month.split('-'))
        prev_year = year - 1
        return f"{prev_year:04d}-{month:02d}"

    def get_next_month(self, year_month: str) -> str:
        """Get next month's year-month string"""
        year, month = map(int, year_month.split('-'))
        if month == 12:
            return f"{year + 1:04d}-01"
        else:
            return f"{year:04d}-{month + 1:02d}"
