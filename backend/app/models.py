from sqlalchemy import Column, Integer, String, Date, DateTime, Numeric, Text, ARRAY, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
from app.database import Base


class SourceRun(Base):
    __tablename__ = "source_runs"

    id = Column(Integer, primary_key=True, index=True)
    source_name = Column(String(100), nullable=False)
    run_started_at = Column(DateTime(timezone=True), server_default=func.now())
    run_finished_at = Column(DateTime(timezone=True))
    status = Column(String(20), nullable=False, default='running')
    rows_fetched = Column(Integer)
    error_message = Column(Text)
    metadata = Column(JSONB)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class IRCCProcessingTime(Base):
    __tablename__ = "ircc_processing_times"

    id = Column(Integer, primary_key=True, index=True)
    source_date = Column(Date, nullable=False)
    program = Column(String(100), nullable=False)
    country_of_applicant = Column(String(100))
    median_processing_days = Column(Integer)
    percentile_80_days = Column(Integer)
    percentile_90_days = Column(Integer)
    service_standard_days = Column(Integer)
    retrieved_at = Column(DateTime(timezone=True), server_default=func.now())
    source_run_id = Column(Integer, ForeignKey('source_runs.id'))

    __table_args__ = (
        UniqueConstraint('source_date', 'program', 'country_of_applicant', name='uix_proc_time'),
    )


class IRCCInventoryMonthly(Base):
    __tablename__ = "ircc_inventory_monthly"

    id = Column(Integer, primary_key=True, index=True)
    year_month = Column(String(7), nullable=False)
    program = Column(String(100), nullable=False)
    applications_in_inventory = Column(Integer, nullable=False)
    service_standard_days = Column(Integer)
    applications_over_standard = Column(Integer)
    retrieved_at = Column(DateTime(timezone=True), server_default=func.now())
    source_run_id = Column(Integer, ForeignKey('source_runs.id'))

    __table_args__ = (
        UniqueConstraint('year_month', 'program', name='uix_inventory'),
    )


class LandingMonthly(Base):
    __tablename__ = "landings_monthly"

    id = Column(Integer, primary_key=True, index=True)
    year_month = Column(String(7), nullable=False)
    landing_type = Column(String(50), nullable=False)
    province = Column(String(2))
    country_of_origin = Column(String(100))
    count = Column(Integer, nullable=False)
    retrieved_at = Column(DateTime(timezone=True), server_default=func.now())
    source_run_id = Column(Integer, ForeignKey('source_runs.id'))

    __table_args__ = (
        UniqueConstraint('year_month', 'landing_type', 'province', 'country_of_origin', name='uix_landing'),
    )


class JobVacancy(Base):
    __tablename__ = "job_vacancies"

    id = Column(Integer, primary_key=True, index=True)
    year_month = Column(String(7), nullable=False)
    province = Column(String(2), nullable=False)
    noc_group = Column(String(10))
    industry = Column(String(100))
    vacancies_count = Column(Integer, nullable=False)
    avg_posted_salary = Column(Numeric(10, 2))
    vacancy_rate = Column(Numeric(5, 2))
    retrieved_at = Column(DateTime(timezone=True), server_default=func.now())
    source_run_id = Column(Integer, ForeignKey('source_runs.id'))

    __table_args__ = (
        UniqueConstraint('year_month', 'province', 'noc_group', 'industry', name='uix_vacancy'),
    )


class COPSProjection(Base):
    __tablename__ = "cops_projections"

    id = Column(Integer, primary_key=True, index=True)
    year = Column(Integer, nullable=False)
    noc_group = Column(String(10), nullable=False)
    province = Column(String(2))
    projected_openings = Column(Integer)
    projected_shortage_index = Column(Numeric(5, 2))
    employment_outlook = Column(String(50))
    retrieved_at = Column(DateTime(timezone=True), server_default=func.now())
    source_run_id = Column(Integer, ForeignKey('source_runs.id'))

    __table_args__ = (
        UniqueConstraint('year', 'noc_group', 'province', name='uix_cops'),
    )


class ProvincialPNP(Base):
    __tablename__ = "provincial_pnp"

    id = Column(Integer, primary_key=True, index=True)
    province = Column(String(2), nullable=False)
    year_month = Column(String(7), nullable=False)
    nominations_allocated = Column(Integer)
    nominations_issued = Column(Integer)
    target_occupations = Column(ARRAY(Text))
    notes = Column(Text)
    retrieved_at = Column(DateTime(timezone=True), server_default=func.now())
    source_run_id = Column(Integer, ForeignKey('source_runs.id'))

    __table_args__ = (
        UniqueConstraint('province', 'year_month', name='uix_pnp'),
    )


class DerivedMetric(Base):
    __tablename__ = "derived_metrics"

    id = Column(Integer, primary_key=True, index=True)
    year_month = Column(String(7), nullable=False)
    province = Column(String(2))
    noc_group = Column(String(10))
    immigrants_landed_count = Column(Integer, default=0)
    vacancies_count = Column(Integer, default=0)
    shortage_ratio = Column(Numeric(10, 2))
    backlog_count = Column(Integer, default=0)
    processing_time_median = Column(Integer)
    processing_delay_index = Column(Numeric(5, 2))
    vacancy_growth_rate = Column(Numeric(5, 2))
    computed_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        UniqueConstraint('year_month', 'province', 'noc_group', name='uix_derived'),
    )


class NOCMapping(Base):
    __tablename__ = "noc_mappings"

    noc_code = Column(String(10), primary_key=True)
    noc_title = Column(String(200), nullable=False)
    noc_version = Column(String(10), default='2021')
    skill_level = Column(String(2))
    broad_category = Column(String(100))


class ProvinceMapping(Base):
    __tablename__ = "province_mappings"

    province_code = Column(String(2), primary_key=True)
    province_name = Column(String(50), nullable=False)
    region = Column(String(50))
