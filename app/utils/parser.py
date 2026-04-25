"""Excel file parser for insurance policy data."""

import pandas as pd
from fastapi import UploadFile
from io import BytesIO


class ExcelParser:
    """Parser for Excel files containing insurance policy data."""
    
    REQUIRED_COLUMNS = [
        "Date",
        "V_POLICY_NO",
        "TOTAL_ANNUAL_PREM",
        "Agent Code",
        "sm",
        "hoa",
        "2025 persist",
        "2026 persist"
    ]
    
    def parse_excel(self, file: UploadFile) -> pd.DataFrame:
        """
        Parse uploaded Excel file into DataFrame.
        
        Args:
            file: Uploaded Excel file
            
        Returns:
            DataFrame with validated columns and converted types
            
        Raises:
            ValueError: Missing required columns
            TypeError: Type conversion failures
        """
        try:
            # Read Excel file
            contents = file.file.read()
            df = pd.read_excel(BytesIO(contents))
            
            # Validate columns
            self.validate_columns(df)
            
            # Convert types
            df = self.convert_types(df)
            
            return df
            
        except Exception as e:
            if isinstance(e, (ValueError, TypeError)):
                raise
            raise ValueError(f"Failed to parse Excel file: {str(e)}")
    
    def validate_columns(self, df: pd.DataFrame) -> None:
        """
        Validate that all required columns are present.
        
        Args:
            df: DataFrame to validate
            
        Raises:
            ValueError: If required columns are missing
        """
        missing_columns = set(self.REQUIRED_COLUMNS) - set(df.columns)
        if missing_columns:
            raise ValueError(f"Missing required columns: {', '.join(sorted(missing_columns))}")
    
    def convert_types(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Convert columns to appropriate types.
        
        Args:
            df: DataFrame to convert
            
        Returns:
            DataFrame with converted types
            
        Raises:
            TypeError: If type conversion fails
        """
        df = df.copy()
        
        # Convert Date column (handle multiple formats)
        try:
            # First, try the format used by datagen: "Jan 06,2026"
            try:
                df['Date'] = pd.to_datetime(df['Date'], format='%b %d,%Y')
            except:
                # Fallback to automatic parsing
                df['Date'] = pd.to_datetime(df['Date'])
        except Exception as e:
            raise TypeError(f"Date conversion failed: {str(e)}")
        
        # Convert TOTAL_ANNUAL_PREM (treat nulls as 0)
        try:
            df['TOTAL_ANNUAL_PREM'] = pd.to_numeric(
                df['TOTAL_ANNUAL_PREM'], 
                errors='coerce'
            ).fillna(0.0)
        except Exception as e:
            raise TypeError(f"TOTAL_ANNUAL_PREM conversion failed: {str(e)}")
        
        # Convert persistency columns (remove % and convert to float)
        for col in ['2025 persist', '2026 persist']:
            try:
                # Handle string values with % symbol
                if df[col].dtype == 'object':
                    df[col] = df[col].astype(str).str.replace('%', '').str.strip()
                
                # Convert to numeric
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0.0)
            except Exception as e:
                raise TypeError(f"{col} conversion failed: {str(e)}")
        
        # Validate required string columns are not null
        for col in ['Agent Code', 'sm', 'hoa', 'V_POLICY_NO']:
            if df[col].isnull().any():
                null_rows = df[df[col].isnull()].index.tolist()
                raise ValueError(
                    f"Missing values in {col} at rows: {null_rows[:5]}"
                    + (" ..." if len(null_rows) > 5 else "")
                )
        
        # Convert code columns to strings (they may be read as numbers)
        for col in ['Agent Code', 'sm', 'hoa']:
            df[col] = df[col].astype(str).str.replace('.0', '', regex=False)
        
        # Ensure V_POLICY_NO is string
        df['V_POLICY_NO'] = df['V_POLICY_NO'].astype(str)
        
        return df
