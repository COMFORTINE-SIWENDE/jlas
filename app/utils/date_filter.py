"""Date filtering utility for policy data."""

import pandas as pd
from datetime import date, datetime


class DateFilter:
    """Filter policy records by date range."""
    
    def filter_by_date_range(
        self, 
        df: pd.DataFrame, 
        start_date: date, 
        end_date: date
    ) -> pd.DataFrame:
        """
        Filter DataFrame by inclusive date range.
        
        Args:
            df: DataFrame with Date column
            start_date: Start of date range (inclusive)
            end_date: End of date range (inclusive)
            
        Returns:
            Filtered DataFrame
            
        Raises:
            ValueError: If start_date > end_date or filtered dataset is empty
        """
        # Validate date range
        if start_date > end_date:
            raise ValueError(
                f"start_date ({start_date}) cannot be after end_date ({end_date})"
            )
        
        # Convert dates to datetime for comparison
        start_dt = pd.Timestamp(start_date)
        end_dt = pd.Timestamp(end_date)
        
        # Filter by date range (inclusive)
        filtered = df[(df['Date'] >= start_dt) & (df['Date'] <= end_dt)].copy()
        
        # Check if result is empty
        if filtered.empty:
            raise ValueError(
                f"No records found for date range {start_date} to {end_date}"
            )
        
        return filtered
    
    def filter_by_month(self, df: pd.DataFrame, month: str) -> pd.DataFrame:
        """
        Filter DataFrame by calendar month.
        
        Args:
            df: DataFrame with Date column
            month: Month in YYYY-MM format
            
        Returns:
            Filtered DataFrame
            
        Raises:
            ValueError: If month format is invalid or filtered dataset is empty
        """
        try:
            # Parse month string
            year, month_num = month.split('-')
            year = int(year)
            month_num = int(month_num)
            
            # Validate month
            if not (1 <= month_num <= 12):
                raise ValueError(f"Invalid month: {month_num}")
            
            # Filter by year and month
            filtered = df[
                (df['Date'].dt.year == year) & 
                (df['Date'].dt.month == month_num)
            ].copy()
            
            # Check if result is empty
            if filtered.empty:
                raise ValueError(f"No records found for month {month}")
            
            return filtered
            
        except ValueError as e:
            if "No records found" in str(e):
                raise
            raise ValueError(f"Invalid month format '{month}': {str(e)}")
