from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import Optional, List
import io
import csv
from datetime import datetime

from app.config import settings
from app.database import get_db
from app import models, schemas
from app.services import analytics, data_export

# Create FastAPI app
app = FastAPI(
    title=settings.api_title,
    version=settings.api_version,
    description=settings.api_description
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.get_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def read_root():
    """Root endpoint with API information"""
    return {
        "name": settings.api_title,
        "version": settings.api_version,
        "description": settings.api_description,
        "documentation": "/docs"
    }


@app.get("/api/status", response_model=schemas.SystemStatus)
def get_system_status(db: Session = Depends(get_db)):
    """
    Get system status including last successful data updates
    """
    return analytics.get_system_status(db)


@app.get("/api/ircc/processing-times", response_model=List[schemas.ProcessingTimeResponse])
def get_processing_times(
    program: Optional[str] = None,
    from_date: Optional[str] = Query(None, alias="from"),
    to_date: Optional[str] = Query(None, alias="to"),
    country: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Get IRCC processing times data

    - **program**: Filter by program (work_permit, express_entry, pnp, study_permit)
    - **from**: Start date (YYYY-MM-DD)
    - **to**: End date (YYYY-MM-DD)
    - **country**: Filter by country of applicant
    """
    return analytics.get_processing_times(
        db, program=program, from_date=from_date, to_date=to_date, country=country
    )


@app.get("/api/ircc/backlog", response_model=List[schemas.BacklogResponse])
def get_backlog(
    from_date: Optional[str] = Query(None, alias="from"),
    to_date: Optional[str] = Query(None, alias="to"),
    program: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Get IRCC application backlog data

    - **from**: Start month (YYYY-MM)
    - **to**: End month (YYYY-MM)
    - **program**: Filter by program
    """
    return analytics.get_backlog_data(
        db, from_date=from_date, to_date=to_date, program=program
    )


@app.get("/api/province-summary", response_model=schemas.ProvinceSummaryResponse)
def get_province_summary(
    province: str = Query(..., description="Province code (e.g., ON, BC)"),
    month: str = Query(..., description="Month in YYYY-MM format"),
    db: Session = Depends(get_db)
):
    """
    Get comprehensive summary for a province in a specific month

    - **province**: Two-letter province code
    - **month**: Year-month in YYYY-MM format
    """
    summary = analytics.get_province_summary(db, province=province, month=month)
    if not summary:
        raise HTTPException(status_code=404, detail=f"No data found for {province} in {month}")
    return summary


@app.get("/api/vacancies", response_model=List[schemas.VacancyResponse])
def get_vacancies(
    province: Optional[str] = None,
    noc_group: Optional[str] = None,
    from_date: Optional[str] = Query(None, alias="from"),
    to_date: Optional[str] = Query(None, alias="to"),
    db: Session = Depends(get_db)
):
    """
    Get job vacancy data

    - **province**: Filter by province code
    - **noc_group**: Filter by NOC group
    - **from**: Start month (YYYY-MM)
    - **to**: End month (YYYY-MM)
    """
    return analytics.get_vacancies(
        db, province=province, noc_group=noc_group, from_date=from_date, to_date=to_date
    )


@app.get("/api/shortage-matrix", response_model=List[schemas.ShortageMatrixItem])
def get_shortage_matrix(
    month: str = Query(..., description="Month in YYYY-MM format"),
    provinces: Optional[List[str]] = Query(None, description="List of province codes"),
    noc_groups: Optional[List[str]] = Query(None, description="List of NOC groups"),
    db: Session = Depends(get_db)
):
    """
    Get shortage matrix data (vacancies vs newcomers) by province and NOC

    - **month**: Year-month in YYYY-MM format
    - **provinces**: Optional list of province codes to filter
    - **noc_groups**: Optional list of NOC groups to filter
    """
    return analytics.get_shortage_matrix(
        db, month=month, provinces=provinces, noc_groups=noc_groups
    )


@app.get("/api/province-rankings", response_model=List[schemas.ProvinceRanking])
def get_province_rankings(
    month: str = Query(..., description="Month in YYYY-MM format"),
    limit: int = Query(13, description="Number of provinces to return"),
    db: Session = Depends(get_db)
):
    """
    Get province rankings by labour demand intensity

    - **month**: Year-month in YYYY-MM format
    - **limit**: Maximum number of provinces to return
    """
    return analytics.get_province_rankings(db, month=month, limit=limit)


@app.get("/api/compare")
def compare_provinces_nocs(
    provinces: List[str] = Query(..., description="Province codes to compare"),
    noc: Optional[str] = Query(None, description="NOC group to filter"),
    from_date: Optional[str] = Query(None, alias="from"),
    to_date: Optional[str] = Query(None, alias="to"),
    db: Session = Depends(get_db)
):
    """
    Compare metrics across provinces and/or NOC groups over time
    """
    return analytics.compare_metrics(
        db, provinces=provinces, noc=noc, from_date=from_date, to_date=to_date
    )


@app.get("/api/export")
def export_data(
    view: str = Query(..., description="View to export: province-summary, processing-times, backlog, shortage-matrix"),
    format: str = Query("csv", description="Export format: csv or json"),
    province: Optional[str] = None,
    month: Optional[str] = None,
    from_date: Optional[str] = Query(None, alias="from"),
    to_date: Optional[str] = Query(None, alias="to"),
    program: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Export data views as CSV or JSON

    - **view**: The data view to export
    - **format**: csv or json
    - Additional parameters depend on the view selected
    """

    if format not in ["csv", "json"]:
        raise HTTPException(status_code=400, detail="Format must be 'csv' or 'json'")

    data = data_export.export_view(
        db,
        view=view,
        province=province,
        month=month,
        from_date=from_date,
        to_date=to_date,
        program=program
    )

    if format == "csv":
        output = io.StringIO()
        if data:
            writer = csv.DictWriter(output, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)

        output.seek(0)
        return StreamingResponse(
            iter([output.getvalue()]),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename={view}_{month or 'export'}.csv"}
        )
    else:
        return data


@app.get("/api/metadata/provinces", response_model=List[schemas.ProvinceInfo])
def get_provinces(db: Session = Depends(get_db)):
    """Get list of all provinces with metadata"""
    return analytics.get_provinces(db)


@app.get("/api/metadata/noc-groups", response_model=List[schemas.NOCInfo])
def get_noc_groups(db: Session = Depends(get_db)):
    """Get list of NOC groups with metadata"""
    return analytics.get_noc_groups(db)


@app.get("/api/metadata/programs")
def get_programs():
    """Get list of immigration programs"""
    return {
        "programs": [
            {"code": "work_permit", "name": "Work Permits"},
            {"code": "express_entry", "name": "Express Entry"},
            {"code": "pnp", "name": "Provincial Nominee Program"},
            {"code": "study_permit", "name": "Study Permits"},
            {"code": "family_sponsorship", "name": "Family Sponsorship"},
            {"code": "refugee", "name": "Refugee & Protected Persons"}
        ]
    }


# Health check endpoint
@app.get("/health")
def health_check():
    """Health check endpoint for monitoring"""
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
