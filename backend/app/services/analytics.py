from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_, desc, text
from typing import Optional, List
from app import models, schemas
from datetime import datetime


def get_system_status(db: Session) -> schemas.SystemStatus:
    """Get overall system status and data freshness"""

    # Get latest run for each source
    subquery = db.query(
        models.SourceRun.source_name,
        func.max(models.SourceRun.run_started_at).label('last_run')
    ).group_by(models.SourceRun.source_name).subquery()

    source_statuses = db.query(models.SourceRun).join(
        subquery,
        and_(
            models.SourceRun.source_name == subquery.c.source_name,
            models.SourceRun.run_started_at == subquery.c.last_run
        )
    ).all()

    # Count records in each table
    record_counts = {
        "processing_times": db.query(models.IRCCProcessingTime).count(),
        "inventory": db.query(models.IRCCInventoryMonthly).count(),
        "landings": db.query(models.LandingMonthly).count(),
        "vacancies": db.query(models.JobVacancy).count(),
        "derived_metrics": db.query(models.DerivedMetric).count(),
    }

    last_updated = max(
        (sr.run_finished_at for sr in source_statuses if sr.run_finished_at),
        default=None
    )

    return schemas.SystemStatus(
        last_updated=last_updated,
        data_sources=[
            schemas.SourceRunStatus(
                source_name=sr.source_name,
                last_run=sr.run_started_at,
                status=sr.status,
                rows_fetched=sr.rows_fetched,
                error_message=sr.error_message
            )
            for sr in source_statuses
        ],
        database_status="connected",
        total_records=record_counts
    )


def get_processing_times(
    db: Session,
    program: Optional[str] = None,
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    country: Optional[str] = None
) -> List[schemas.ProcessingTimeResponse]:
    """Get processing times with optional filters"""

    query = db.query(
        models.IRCCProcessingTime,
        (
            func.round(
                func.cast(models.IRCCProcessingTime.median_processing_days, Float) /
                func.nullif(models.IRCCProcessingTime.service_standard_days, 0),
                2
            )
        ).label('delay_index')
    )

    if program:
        query = query.filter(models.IRCCProcessingTime.program == program)
    if from_date:
        query = query.filter(models.IRCCProcessingTime.source_date >= from_date)
    if to_date:
        query = query.filter(models.IRCCProcessingTime.source_date <= to_date)
    if country:
        query = query.filter(models.IRCCProcessingTime.country_of_applicant == country)

    query = query.order_by(models.IRCCProcessingTime.source_date.desc())

    results = []
    for pt, delay_idx in query.all():
        results.append(schemas.ProcessingTimeResponse(
            source_date=pt.source_date,
            program=pt.program,
            country_of_applicant=pt.country_of_applicant,
            median_processing_days=pt.median_processing_days,
            percentile_90_days=pt.percentile_90_days,
            service_standard_days=pt.service_standard_days,
            delay_index=float(delay_idx) if delay_idx else None
        ))

    return results


def get_backlog_data(
    db: Session,
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    program: Optional[str] = None
) -> List[schemas.BacklogResponse]:
    """Get backlog/inventory data"""

    query = db.query(models.IRCCInventoryMonthly)

    if program:
        query = query.filter(models.IRCCInventoryMonthly.program == program)
    if from_date:
        query = query.filter(models.IRCCInventoryMonthly.year_month >= from_date)
    if to_date:
        query = query.filter(models.IRCCInventoryMonthly.year_month <= to_date)

    query = query.order_by(models.IRCCInventoryMonthly.year_month.desc())

    return [schemas.BacklogResponse.model_validate(item) for item in query.all()]


def get_vacancies(
    db: Session,
    province: Optional[str] = None,
    noc_group: Optional[str] = None,
    from_date: Optional[str] = None,
    to_date: Optional[str] = None
) -> List[schemas.VacancyResponse]:
    """Get job vacancy data"""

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
    if noc_group:
        query = query.filter(models.JobVacancy.noc_group == noc_group)
    if from_date:
        query = query.filter(models.JobVacancy.year_month >= from_date)
    if to_date:
        query = query.filter(models.JobVacancy.year_month <= to_date)

    query = query.order_by(models.JobVacancy.year_month.desc())

    results = []
    for jv, prov_name, noc_title in query.all():
        results.append(schemas.VacancyResponse(
            year_month=jv.year_month,
            province=jv.province,
            province_name=prov_name,
            noc_group=jv.noc_group,
            noc_title=noc_title,
            industry=jv.industry,
            vacancies_count=jv.vacancies_count,
            avg_posted_salary=float(jv.avg_posted_salary) if jv.avg_posted_salary else None,
            vacancy_rate=float(jv.vacancy_rate) if jv.vacancy_rate else None
        ))

    return results


def get_shortage_matrix(
    db: Session,
    month: str,
    provinces: Optional[List[str]] = None,
    noc_groups: Optional[List[str]] = None
) -> List[schemas.ShortageMatrixItem]:
    """Get shortage matrix (vacancies vs newcomers) by province and NOC"""

    query = db.query(
        models.DerivedMetric,
        models.ProvinceMapping.province_name,
        models.NOCMapping.noc_title
    ).outerjoin(
        models.ProvinceMapping,
        models.DerivedMetric.province == models.ProvinceMapping.province_code
    ).outerjoin(
        models.NOCMapping,
        models.DerivedMetric.noc_group == models.NOCMapping.noc_code
    ).filter(
        models.DerivedMetric.year_month == month,
        models.DerivedMetric.province.isnot(None),
        models.DerivedMetric.noc_group.isnot(None)
    )

    if provinces:
        query = query.filter(models.DerivedMetric.province.in_(provinces))
    if noc_groups:
        query = query.filter(models.DerivedMetric.noc_group.in_(noc_groups))

    query = query.order_by(desc(models.DerivedMetric.shortage_ratio))

    results = []
    for dm, prov_name, noc_title in query.all():
        # Generate commentary
        commentary = generate_commentary(dm)

        results.append(schemas.ShortageMatrixItem(
            province=dm.province,
            province_name=prov_name,
            noc_group=dm.noc_group,
            noc_title=noc_title,
            vacancies_count=dm.vacancies_count,
            immigrants_landed_count=dm.immigrants_landed_count,
            shortage_ratio=float(dm.shortage_ratio) if dm.shortage_ratio else None,
            commentary=commentary
        ))

    return results


def get_province_rankings(
    db: Session,
    month: str,
    limit: int = 13
) -> List[schemas.ProvinceRanking]:
    """Get province rankings by labour demand"""

    # Aggregate metrics by province
    query = db.query(
        models.DerivedMetric.province,
        models.ProvinceMapping.province_name,
        func.sum(models.DerivedMetric.vacancies_count).label('total_vacancies'),
        func.sum(models.DerivedMetric.immigrants_landed_count).label('total_newcomers'),
        func.avg(models.DerivedMetric.shortage_ratio).label('avg_shortage_ratio'),
        func.avg(models.DerivedMetric.vacancy_growth_rate).label('avg_growth'),
        func.sum(models.DerivedMetric.backlog_count).label('total_backlog')
    ).join(
        models.ProvinceMapping,
        models.DerivedMetric.province == models.ProvinceMapping.province_code
    ).filter(
        models.DerivedMetric.year_month == month,
        models.DerivedMetric.province.isnot(None)
    ).group_by(
        models.DerivedMetric.province,
        models.ProvinceMapping.province_name
    )

    results = query.all()

    # Calculate need score and rank
    rankings = []
    for i, (prov, prov_name, vacancies, newcomers, shortage, growth, backlog) in enumerate(results):
        # Weighted score: vacancy_rate (50%), shortage_ratio (30%), vacancy_growth (20%)
        vacancy_norm = min((vacancies or 0) / 10000, 1.0) * 50
        shortage_norm = min((shortage or 0) / 10, 1.0) * 30
        growth_norm = min(max((growth or 0) / 50, 0), 1.0) * 20

        need_score = vacancy_norm + shortage_norm + growth_norm

        # Generate badges
        badges = []
        if shortage and shortage > 5:
            badges.append("acute_shortage")
        if growth and growth > 20:
            badges.append("vacancy_surge")
        if backlog and backlog > 5000:
            badges.append("high_backlog")

        rankings.append({
            "province": prov,
            "province_name": prov_name,
            "need_score": need_score,
            "total_vacancies": vacancies or 0,
            "total_newcomers": newcomers or 0,
            "avg_shortage_ratio": float(shortage) if shortage else 0.0,
            "vacancy_growth_rate": float(growth) if growth else None,
            "backlog_indicator": "high" if backlog and backlog > 5000 else "normal",
            "badges": badges
        })

    # Sort by need score
    rankings.sort(key=lambda x: x["need_score"], reverse=True)

    # Add rank
    for i, r in enumerate(rankings[:limit]):
        r["rank"] = i + 1

    return [schemas.ProvinceRanking(**r) for r in rankings[:limit]]


def get_province_summary(
    db: Session,
    province: str,
    month: str
) -> Optional[schemas.ProvinceSummaryResponse]:
    """Get comprehensive province summary"""

    # Aggregate province metrics
    metrics = db.query(
        func.sum(models.DerivedMetric.vacancies_count).label('total_vacancies'),
        func.sum(models.DerivedMetric.immigrants_landed_count).label('total_newcomers'),
        func.avg(models.DerivedMetric.shortage_ratio).label('avg_shortage'),
        func.avg(models.DerivedMetric.vacancy_growth_rate).label('avg_growth'),
        func.sum(models.DerivedMetric.backlog_count).label('total_backlog'),
        func.avg(models.DerivedMetric.processing_time_median).label('avg_processing')
    ).filter(
        models.DerivedMetric.province == province,
        models.DerivedMetric.year_month == month
    ).first()

    if not metrics or not metrics.total_vacancies:
        return None

    # Get province name
    prov_mapping = db.query(models.ProvinceMapping).filter(
        models.ProvinceMapping.province_code == province
    ).first()

    # Get top shortage occupations
    top_shortages = db.query(
        models.DerivedMetric.noc_group,
        models.NOCMapping.noc_title,
        models.DerivedMetric.shortage_ratio,
        models.DerivedMetric.vacancies_count
    ).outerjoin(
        models.NOCMapping,
        models.DerivedMetric.noc_group == models.NOCMapping.noc_code
    ).filter(
        models.DerivedMetric.province == province,
        models.DerivedMetric.year_month == month,
        models.DerivedMetric.noc_group.isnot(None)
    ).order_by(
        desc(models.DerivedMetric.shortage_ratio)
    ).limit(5).all()

    top_occ_list = [
        {
            "noc_group": noc,
            "noc_title": title or "Unknown",
            "shortage_ratio": float(ratio) if ratio else 0.0,
            "vacancies": vacancies
        }
        for noc, title, ratio, vacancies in top_shortages
    ]

    # Generate commentary
    commentary = []
    if metrics.avg_shortage and metrics.avg_shortage > 5:
        commentary.append(
            f"Acute shortage: {metrics.total_vacancies} vacancies vs {metrics.total_newcomers} newcomers in {prov_mapping.province_name if prov_mapping else province}."
        )
    if metrics.avg_processing and metrics.avg_processing > 100:
        commentary.append(
            f"Processing times averaging {int(metrics.avg_processing)} days, potential delays in workforce supply."
        )
    if metrics.avg_growth and metrics.avg_growth > 20:
        commentary.append(
            f"Vacancy growth surged by {int(metrics.avg_growth)}% vs last 12 months."
        )

    if not commentary:
        commentary.append(
            f"{prov_mapping.province_name if prov_mapping else province} has {metrics.total_vacancies} job vacancies with {metrics.total_newcomers} newcomers arriving."
        )

    return schemas.ProvinceSummaryResponse(
        province=province,
        province_name=prov_mapping.province_name if prov_mapping else province,
        year_month=month,
        total_vacancies=metrics.total_vacancies or 0,
        total_newcomers=metrics.total_newcomers or 0,
        shortage_ratio=float(metrics.avg_shortage) if metrics.avg_shortage else 0.0,
        vacancy_growth_rate=float(metrics.avg_growth) if metrics.avg_growth else None,
        top_shortage_occupations=top_occ_list,
        backlog_count=metrics.total_backlog,
        processing_time_median=int(metrics.avg_processing) if metrics.avg_processing else None,
        commentary=commentary
    )


def compare_metrics(
    db: Session,
    provinces: List[str],
    noc: Optional[str] = None,
    from_date: Optional[str] = None,
    to_date: Optional[str] = None
):
    """Compare metrics across provinces"""

    query = db.query(models.DerivedMetric).filter(
        models.DerivedMetric.province.in_(provinces)
    )

    if noc:
        query = query.filter(models.DerivedMetric.noc_group == noc)
    if from_date:
        query = query.filter(models.DerivedMetric.year_month >= from_date)
    if to_date:
        query = query.filter(models.DerivedMetric.year_month <= to_date)

    query = query.order_by(models.DerivedMetric.year_month)

    results = query.all()

    # Group by month and province for comparison
    comparison = {}
    for dm in results:
        month = dm.year_month
        if month not in comparison:
            comparison[month] = {}

        comparison[month][dm.province] = {
            "vacancies": dm.vacancies_count,
            "newcomers": dm.immigrants_landed_count,
            "shortage_ratio": float(dm.shortage_ratio) if dm.shortage_ratio else None,
            "growth_rate": float(dm.vacancy_growth_rate) if dm.vacancy_growth_rate else None
        }

    return comparison


def get_provinces(db: Session) -> List[schemas.ProvinceInfo]:
    """Get all provinces"""
    provinces = db.query(models.ProvinceMapping).order_by(models.ProvinceMapping.province_name).all()
    return [schemas.ProvinceInfo.model_validate(p) for p in provinces]


def get_noc_groups(db: Session) -> List[schemas.NOCInfo]:
    """Get all NOC groups"""
    nocs = db.query(models.NOCMapping).order_by(models.NOCMapping.noc_title).all()
    return [schemas.NOCInfo.model_validate(n) for n in nocs]


def generate_commentary(metric: models.DerivedMetric) -> List[str]:
    """Generate auto-commentary for a metric"""
    commentary = []

    if metric.shortage_ratio and metric.shortage_ratio > 5:
        commentary.append(
            f"Acute shortage: {metric.vacancies_count} vacancies vs {metric.immigrants_landed_count} newcomers."
        )

    if metric.processing_delay_index and metric.processing_delay_index > 2:
        commentary.append(
            f"Processing times are {int(metric.processing_delay_index)}x service standard."
        )

    if metric.vacancy_growth_rate and metric.vacancy_growth_rate > 20:
        commentary.append(
            f"Vacancy growth surged by {int(metric.vacancy_growth_rate)}% vs last year."
        )

    return commentary


# Import Float for type hints
from sqlalchemy import Float
