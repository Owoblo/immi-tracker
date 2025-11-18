from sqlalchemy.orm import Session
from typing import Optional, List, Dict, Any
from app import models
from sqlalchemy import and_


def export_view(
    db: Session,
    view: str,
    province: Optional[str] = None,
    month: Optional[str] = None,
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    program: Optional[str] = None
) -> List[Dict[str, Any]]:
    """Export data views as dict list for CSV/JSON conversion"""

    if view == "province-summary":
        return export_province_summary(db, province, month)
    elif view == "processing-times":
        return export_processing_times(db, program, from_date, to_date)
    elif view == "backlog":
        return export_backlog(db, program, from_date, to_date)
    elif view == "shortage-matrix":
        return export_shortage_matrix(db, month, province)
    elif view == "vacancies":
        return export_vacancies(db, province, from_date, to_date)
    else:
        return []


def export_province_summary(
    db: Session,
    province: Optional[str],
    month: Optional[str]
) -> List[Dict[str, Any]]:
    """Export province summary data"""

    query = db.query(
        models.DerivedMetric.province,
        models.ProvinceMapping.province_name,
        models.DerivedMetric.year_month,
        models.DerivedMetric.noc_group,
        models.NOCMapping.noc_title,
        models.DerivedMetric.vacancies_count,
        models.DerivedMetric.immigrants_landed_count,
        models.DerivedMetric.shortage_ratio,
        models.DerivedMetric.vacancy_growth_rate
    ).outerjoin(
        models.ProvinceMapping,
        models.DerivedMetric.province == models.ProvinceMapping.province_code
    ).outerjoin(
        models.NOCMapping,
        models.DerivedMetric.noc_group == models.NOCMapping.noc_code
    )

    if province:
        query = query.filter(models.DerivedMetric.province == province)
    if month:
        query = query.filter(models.DerivedMetric.year_month == month)

    results = query.all()

    return [
        {
            "province": r[0],
            "province_name": r[1],
            "year_month": r[2],
            "noc_group": r[3],
            "noc_title": r[4],
            "vacancies": r[5],
            "newcomers": r[6],
            "shortage_ratio": float(r[7]) if r[7] else None,
            "vacancy_growth_rate": float(r[8]) if r[8] else None
        }
        for r in results
    ]


def export_processing_times(
    db: Session,
    program: Optional[str],
    from_date: Optional[str],
    to_date: Optional[str]
) -> List[Dict[str, Any]]:
    """Export processing times data"""

    query = db.query(models.IRCCProcessingTime)

    if program:
        query = query.filter(models.IRCCProcessingTime.program == program)
    if from_date:
        query = query.filter(models.IRCCProcessingTime.source_date >= from_date)
    if to_date:
        query = query.filter(models.IRCCProcessingTime.source_date <= to_date)

    query = query.order_by(models.IRCCProcessingTime.source_date)

    results = query.all()

    return [
        {
            "date": r.source_date.isoformat() if r.source_date else None,
            "program": r.program,
            "country": r.country_of_applicant,
            "median_days": r.median_processing_days,
            "p90_days": r.percentile_90_days,
            "service_standard_days": r.service_standard_days
        }
        for r in results
    ]


def export_backlog(
    db: Session,
    program: Optional[str],
    from_date: Optional[str],
    to_date: Optional[str]
) -> List[Dict[str, Any]]:
    """Export backlog data"""

    query = db.query(models.IRCCInventoryMonthly)

    if program:
        query = query.filter(models.IRCCInventoryMonthly.program == program)
    if from_date:
        query = query.filter(models.IRCCInventoryMonthly.year_month >= from_date)
    if to_date:
        query = query.filter(models.IRCCInventoryMonthly.year_month <= to_date)

    query = query.order_by(models.IRCCInventoryMonthly.year_month)

    results = query.all()

    return [
        {
            "year_month": r.year_month,
            "program": r.program,
            "applications_in_inventory": r.applications_in_inventory,
            "applications_over_standard": r.applications_over_standard,
            "service_standard_days": r.service_standard_days
        }
        for r in results
    ]


def export_shortage_matrix(
    db: Session,
    month: Optional[str],
    province: Optional[str]
) -> List[Dict[str, Any]]:
    """Export shortage matrix data"""

    query = db.query(
        models.DerivedMetric.province,
        models.ProvinceMapping.province_name,
        models.DerivedMetric.noc_group,
        models.NOCMapping.noc_title,
        models.DerivedMetric.vacancies_count,
        models.DerivedMetric.immigrants_landed_count,
        models.DerivedMetric.shortage_ratio
    ).outerjoin(
        models.ProvinceMapping,
        models.DerivedMetric.province == models.ProvinceMapping.province_code
    ).outerjoin(
        models.NOCMapping,
        models.DerivedMetric.noc_group == models.NOCMapping.noc_code
    ).filter(
        models.DerivedMetric.province.isnot(None),
        models.DerivedMetric.noc_group.isnot(None)
    )

    if month:
        query = query.filter(models.DerivedMetric.year_month == month)
    if province:
        query = query.filter(models.DerivedMetric.province == province)

    query = query.order_by(models.DerivedMetric.shortage_ratio.desc())

    results = query.all()

    return [
        {
            "province": r[0],
            "province_name": r[1],
            "noc_group": r[2],
            "noc_title": r[3],
            "vacancies": r[4],
            "newcomers": r[5],
            "shortage_ratio": float(r[6]) if r[6] else None
        }
        for r in results
    ]


def export_vacancies(
    db: Session,
    province: Optional[str],
    from_date: Optional[str],
    to_date: Optional[str]
) -> List[Dict[str, Any]]:
    """Export vacancies data"""

    query = db.query(
        models.JobVacancy,
        models.ProvinceMapping.province_name,
        models.NOCMapping.noc_title
    ).outerjoin(
        models.ProvinceMapping,
        models.JobVacancy.province == models.ProvinceMapping.province_code
    ).outerjoin(
        models.NOCMapping,
        models.JobVacancy.noc_group == models.NOCMapping.noc_code
    )

    if province:
        query = query.filter(models.JobVacancy.province == province)
    if from_date:
        query = query.filter(models.JobVacancy.year_month >= from_date)
    if to_date:
        query = query.filter(models.JobVacancy.year_month <= to_date)

    query = query.order_by(models.JobVacancy.year_month)

    results = query.all()

    return [
        {
            "year_month": jv.year_month,
            "province": jv.province,
            "province_name": pname,
            "noc_group": jv.noc_group,
            "noc_title": ntitle,
            "industry": jv.industry,
            "vacancies": jv.vacancies_count,
            "avg_salary": float(jv.avg_posted_salary) if jv.avg_posted_salary else None,
            "vacancy_rate": float(jv.vacancy_rate) if jv.vacancy_rate else None
        }
        for jv, pname, ntitle in results
    ]
