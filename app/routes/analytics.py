"""Analytics API endpoints."""

from datetime import date
from typing import Optional
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import StreamingResponse

from app.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/analyze", tags=["analytics"])
analytics_service = AnalyticsService()


@router.post("/weekly")
async def analyze_weekly(
    start_date: date = Form(..., description="Start date (YYYY-MM-DD)"),
    end_date: date = Form(..., description="End date (YYYY-MM-DD)"),
    file: UploadFile = File(..., description="Excel file with policy data"),
    persistency_threshold_2025: Optional[float] = Form(
        70.0, description="2025 persistency threshold (0-100, default 70)"
    ),
    persistency_threshold_2026: Optional[float] = Form(
        80.0, description="2026 persistency threshold (0-100, default 80)"
    ),
):
    """
    Process weekly agent awards.

    Returns an Excel report with:
    - Weekly Awards sheet (ANP-tier awards + leadership bonuses + Top Achievers)
    - Product Type Breakdown sheet
    - Leadership Board sheet
    - SM Summary sheet
    - HOA Summary sheet
    - Raw Aggregation sheet

    Persistency thresholds are customizable (defaults: 2025=70%, 2026=80%).
    Agents failing persistency are flagged with 'Qualified wst persistency' but still receive awards.
    """
    if not file.filename.endswith((".xlsx", ".xls")):
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. Please upload an Excel file (.xlsx or .xls)",
        )

    # Validate threshold ranges
    for label, val in [
        ("persistency_threshold_2025", persistency_threshold_2025),
        ("persistency_threshold_2026", persistency_threshold_2026),
    ]:
        if val is not None and not (0 <= val <= 100):
            raise HTTPException(
                status_code=400,
                detail=f"{label} must be between 0 and 100, got {val}",
            )

    report = analytics_service.process_weekly_awards(
        file=file,
        start_date=start_date,
        end_date=end_date,
        persistency_threshold_2025=persistency_threshold_2025 or 70.0,
        persistency_threshold_2026=persistency_threshold_2026 or 80.0,
    )

    return StreamingResponse(
        report,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": (
                f"attachment; filename=weekly_awards_{start_date}_to_{end_date}.xlsx"
            )
        },
    )


@router.post("/monthly")
async def analyze_monthly(
    file: UploadFile = File(..., description="Excel file with policy data"),
    month: Optional[str] = Form(None, description="Month in YYYY-MM format"),
    start_date: Optional[date] = Form(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[date] = Form(None, description="End date (YYYY-MM-DD)"),
    persistency_threshold_2025: Optional[float] = Form(
        70.0, description="2025 persistency threshold (0-100, default 70)"
    ),
    persistency_threshold_2026: Optional[float] = Form(
        80.0, description="2026 persistency threshold (0-100, default 80)"
    ),
):
    """
    Process monthly agent awards.

    Returns an Excel report with:
    - Monthly Awards sheet (NOPS + ANP + Growth + Leadership + Top Achievers)
    - Product Type Breakdown sheet
    - Leadership Board sheet
    - SM Summary sheet
    - HOA Summary sheet
    - Raw Aggregation sheet

    Provide either 'month' (YYYY-MM) OR ('start_date' AND 'end_date'), not both.
    Persistency thresholds are customizable (defaults: 2025=70%, 2026=80%).
    """
    if not file.filename.endswith((".xlsx", ".xls")):
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. Please upload an Excel file (.xlsx or .xls)",
        )

    if month and (start_date or end_date):
        raise HTTPException(
            status_code=400,
            detail="Provide either 'month' OR 'start_date' and 'end_date', not both",
        )

    if not month and not (start_date and end_date):
        raise HTTPException(
            status_code=400,
            detail="Must provide either 'month' OR both 'start_date' and 'end_date'",
        )

    # Validate threshold ranges
    for label, val in [
        ("persistency_threshold_2025", persistency_threshold_2025),
        ("persistency_threshold_2026", persistency_threshold_2026),
    ]:
        if val is not None and not (0 <= val <= 100):
            raise HTTPException(
                status_code=400,
                detail=f"{label} must be between 0 and 100, got {val}",
            )

    report = analytics_service.process_monthly_awards(
        file=file,
        month=month,
        start_date=start_date,
        end_date=end_date,
        persistency_threshold_2025=persistency_threshold_2025 or 70.0,
        persistency_threshold_2026=persistency_threshold_2026 or 80.0,
    )

    filename = (
        f"monthly_awards_{month}.xlsx"
        if month
        else f"monthly_awards_{start_date}_to_{end_date}.xlsx"
    )

    return StreamingResponse(
        report,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
