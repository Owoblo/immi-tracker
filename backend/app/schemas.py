from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime, date


# Response schemas

class ProcessingTimeResponse(BaseModel):
    source_date: date
    program: str
    country_of_applicant: Optional[str] = None
    median_processing_days: Optional[int] = None
    percentile_90_days: Optional[int] = None
    service_standard_days: Optional[int] = None
    delay_index: Optional[float] = None

    class Config:
        from_attributes = True


class BacklogResponse(BaseModel):
    year_month: str
    program: str
    applications_in_inventory: int
    applications_over_standard: Optional[int] = None
    service_standard_days: Optional[int] = None

    class Config:
        from_attributes = True


class VacancyResponse(BaseModel):
    year_month: str
    province: str
    province_name: Optional[str] = None
    noc_group: Optional[str] = None
    noc_title: Optional[str] = None
    industry: Optional[str] = None
    vacancies_count: int
    avg_posted_salary: Optional[float] = None
    vacancy_rate: Optional[float] = None

    class Config:
        from_attributes = True


class ShortageMatrixItem(BaseModel):
    province: str
    province_name: Optional[str] = None
    noc_group: str
    noc_title: Optional[str] = None
    vacancies_count: int
    immigrants_landed_count: int
    shortage_ratio: Optional[float] = None
    commentary: Optional[List[str]] = None

    class Config:
        from_attributes = True


class ProvinceRanking(BaseModel):
    rank: int
    province: str
    province_name: str
    need_score: float
    total_vacancies: int
    total_newcomers: int
    avg_shortage_ratio: float
    vacancy_growth_rate: Optional[float] = None
    backlog_indicator: Optional[str] = None
    badges: List[str] = []

    class Config:
        from_attributes = True


class ProvinceSummaryResponse(BaseModel):
    province: str
    province_name: str
    year_month: str
    total_vacancies: int
    total_newcomers: int
    shortage_ratio: float
    vacancy_growth_rate: Optional[float] = None
    top_shortage_occupations: List[Dict[str, Any]]
    backlog_count: Optional[int] = None
    processing_time_median: Optional[int] = None
    commentary: List[str]

    class Config:
        from_attributes = True


class SourceRunStatus(BaseModel):
    source_name: str
    last_run: Optional[datetime] = None
    status: Optional[str] = None
    rows_fetched: Optional[int] = None
    error_message: Optional[str] = None

    class Config:
        from_attributes = True


class SystemStatus(BaseModel):
    last_updated: Optional[datetime] = None
    data_sources: List[SourceRunStatus]
    database_status: str
    total_records: Dict[str, int]

    class Config:
        from_attributes = True


class ProvinceInfo(BaseModel):
    province_code: str
    province_name: str
    region: Optional[str] = None

    class Config:
        from_attributes = True


class NOCInfo(BaseModel):
    noc_code: str
    noc_title: str
    noc_version: Optional[str] = None
    skill_level: Optional[str] = None
    broad_category: Optional[str] = None

    class Config:
        from_attributes = True


# Request schemas

class DataIngestionRequest(BaseModel):
    source_name: str
    force_refresh: bool = False
