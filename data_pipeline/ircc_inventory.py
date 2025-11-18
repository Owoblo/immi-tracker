from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import logging
import random
from app.models import IRCCInventoryMonthly
from data_pipeline.base_ingester import BaseIngester

logger = logging.getLogger(__name__)


class IRCCInventoryIngester(BaseIngester):
    """
    Ingests IRCC monthly inventory (backlog) data

    NOTE: Sample implementation with mock data.
    Real source: IRCC monthly operational reports / Open Government datasets
    """

    def __init__(self):
        super().__init__("ircc_inventory_monthly")
        self.programs = [
            "work_permit",
            "express_entry",
            "pnp",
            "study_permit",
            "family_sponsorship"
        ]

    def generate_sample_data(self) -> list:
        """Generate sample inventory data"""
        data = []

        # Generate data for last 24 months
        end_month = datetime.now()
        start_month = end_month - timedelta(days=730)

        current = start_month
        while current <= end_month:
            year_month = current.strftime("%Y-%m")

            for program in self.programs:
                # Simulate backlog with some growth trend
                base_inventory = {
                    "work_permit": 50000,
                    "express_entry": 80000,
                    "pnp": 30000,
                    "study_permit": 40000,
                    "family_sponsorship": 60000
                }[program]

                # Add some volatility and growth
                months_elapsed = (current.year - start_month.year) * 12 + (current.month - start_month.month)
                growth_factor = 1 + (months_elapsed * 0.01)  # 1% monthly growth
                inventory = int(base_inventory * growth_factor * random.uniform(0.9, 1.1))

                # Percentage over service standard
                over_standard_pct = random.uniform(0.2, 0.4)
                over_standard = int(inventory * over_standard_pct)

                data.append({
                    "year_month": year_month,
                    "program": program,
                    "applications_in_inventory": inventory,
                    "service_standard_days": {
                        "work_permit": 60,
                        "express_entry": 180,
                        "pnp": 120,
                        "study_permit": 60,
                        "family_sponsorship": 365
                    }[program],
                    "applications_over_standard": over_standard
                })

            # Move to next month
            if current.month == 12:
                current = current.replace(year=current.year + 1, month=1)
            else:
                current = current.replace(month=current.month + 1)

        return data

    def ingest(self, db: Session) -> int:
        """Ingest inventory data"""

        data = self.generate_sample_data()
        rows_inserted = 0

        for item in data:
            try:
                existing = db.query(IRCCInventoryMonthly).filter(
                    IRCCInventoryMonthly.year_month == item["year_month"],
                    IRCCInventoryMonthly.program == item["program"]
                ).first()

                if existing:
                    for key, value in item.items():
                        setattr(existing, key, value)
                else:
                    record = IRCCInventoryMonthly(**item)
                    db.add(record)

                rows_inserted += 1

            except Exception as e:
                logger.error(f"Error inserting inventory record: {e}")
                continue

        db.commit()
        return rows_inserted
