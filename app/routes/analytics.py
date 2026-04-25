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
    file: UploadFile = File(..., description="Excel file with policy data")
):
    """
    Process weekly analytics.
    
    Args:
        start_date: Start of date range (inclusive)
        end_date: End of date range (inclusive)
        file: Excel file containing policy data
        
    Returns:
        Excel file with multi-sheet analytics report
    """
    # Validate file type
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. Please upload an Excel file (.xlsx or .xls)"
        )
    
    # Process analytics
    report = analytics_service.process_weekly_analytics(file, start_date, end_date)
    
    # Return as streaming response
    return StreamingResponse(
        report,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": f"attachment; filename=weekly_analytics_{start_date}_to_{end_date}.xlsx"
        }
    )


@router.post("/monthly")
async def analyze_monthly(
    month: Optional[str] = Form(None, description="Month in YYYY-MM format"),
    start_date: Optional[date] = Form(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[date] = Form(None, description="End date (YYYY-MM-DD)"),
    file: UploadFile = File(..., description="Excel file with policy data")
):
    """
    Process monthly analytics.
    
    Args:
        month: Month in YYYY-MM format (optional)
        start_date: Start of custom date range (optional)
        end_date: End of custom date range (optional)
        file: Excel file containing policy data
        
    Returns:
        Excel file with multi-sheet analytics report
        
    Note:
        Provide either 'month' OR ('start_date' AND 'end_date'), not both.
    """
    # Validate file type
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. Please upload an Excel file (.xlsx or .xls)"
        )
    
    # Validate date parameters
    if month and (start_date or end_date):
        raise HTTPException(
            status_code=400,
            detail="Provide either 'month' OR 'start_date' and 'end_date', not both"
        )
    
    if not month and not (start_date and end_date):
        raise HTTPException(
            status_code=400,
            detail="Must provide either 'month' OR both 'start_date' and 'end_date'"
        )
    
    # Process analytics
    report = analytics_service.process_monthly_analytics(
        file=file,
        month=month,
        start_date=start_date,
        end_date=end_date
    )
    
    # Determine filename
    if month:
        filename = f"monthly_analytics_{month}.xlsx"
    else:
        filename = f"monthly_analytics_{start_date}_to_{end_date}.xlsx"
    
    # Return as streaming response
    return StreamingResponse(
        report,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": f"attachment; filename={filename}"
        }
    )
