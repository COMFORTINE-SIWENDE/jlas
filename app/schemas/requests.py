"""Request and response models for API endpoints."""

from datetime import date
from typing import Optional
from pydantic import BaseModel, Field, model_validator


class WeeklyAnalyticsRequest(BaseModel):
    """Request model for weekly analytics endpoint."""
    
    start_date: date
    end_date: date


class MonthlyAnalyticsRequest(BaseModel):
    """Request model for monthly analytics endpoint."""
    
    month: Optional[str] = Field(None, pattern=r"^\d{4}-\d{2}$", description="Month in YYYY-MM format")
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    
    @model_validator(mode='after')
    def validate_date_params(self):
        """Ensure exactly one of (month) OR (start_date AND end_date) is provided."""
        month = self.month
        start = self.start_date
        end = self.end_date
        
        if month and (start or end):
            raise ValueError("Provide either 'month' OR 'start_date' and 'end_date', not both")
        if not month and not (start and end):
            raise ValueError("Must provide either 'month' OR both 'start_date' and 'end_date'")
        
        return self


class ErrorResponse(BaseModel):
    """Error response model."""
    
    error: str
    details: Optional[dict] = None
