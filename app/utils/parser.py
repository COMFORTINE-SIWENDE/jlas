"""Excel file parser for insurance policy data."""

import pandas as pd
from fastapi import UploadFile
from io import BytesIO


# Maps known column name variants (from real files) → canonical names
COLUMN_ALIASES: dict[str, str] = {
    # vintage
    "Vinage": "vintage",
    "Vintage": "vintage",
    "vintage": "vintage",
    # product_type
    "Produc type": "product_type",
    "Product type": "product_type",
    "Product Type": "product_type",
    "product_type": "product_type",
    # ANP_growth
    "ANP Growh": "ANP_growth",
    "ANP Growth": "ANP_growth",
    "ANP_growth": "ANP_growth",
    "ANP growth": "ANP_growth",
    # GWP
    "GWP": "GWP",
    # frequency
    "frequency": "frequency",
    "Frequency": "frequency",
}

# Maps known product-type spelling variants → canonical values
PRODUCT_TYPE_ALIASES: dict[str, str] = {
    "conventional": "Conventional",
    "convenional": "Conventional",
    "convential": "Conventional",
    "faida sp": "Faida SP",
    "faidaap": "Faida SP",
    "faida": "Faida",
    "risk": "Risk",
}

# Maps known frequency variants → canonical values
FREQUENCY_ALIASES: dict[str, str] = {
    "annual": "annual",
    "annually": "annual",
    "yearly": "annual",
    "single": "single",
    "regular": "regular",
    "monthly": "regular",
    "quarterly": "regular",
    "half yearly": "regular",
    "half-yearly": "regular",
    "bi-annual": "regular",
    "biannual": "regular",
}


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
        "2026 persist",
        "vintage",
        "product_type",
        "ANP_growth",
        "GWP",
        "frequency",
    ]

    VALID_PRODUCT_TYPES = {"Conventional", "Faida", "Faida SP", "Risk"}
    VALID_FREQUENCIES = {"annual", "single", "regular"}
    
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

            # Normalise column names using alias map
            df = self._normalise_columns(df)

            # Validate columns
            self.validate_columns(df)
            
            # Convert types
            df = self.convert_types(df)
            
            return df
            
        except Exception as e:
            if isinstance(e, (ValueError, TypeError)):
                raise
            raise ValueError(f"Failed to parse Excel file: {str(e)}")
    
    def _normalise_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Rename columns using the alias map so downstream code uses canonical names."""
        rename = {}
        for col in df.columns:
            if col in COLUMN_ALIASES:
                rename[col] = COLUMN_ALIASES[col]
        if rename:
            df = df.rename(columns=rename)
        return df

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
        
        # Convert vintage column (years as float, treat nulls as 0)
        try:
            df['vintage'] = pd.to_numeric(
                df['vintage'], 
                errors='coerce'
            ).fillna(0.0)
        except Exception as e:
            raise TypeError(f"vintage conversion failed: {str(e)}")
        
        # Validate and convert product_type column
        try:
            df['product_type'] = (
                df['product_type']
                .astype(str)
                .str.strip()
                .apply(lambda v: PRODUCT_TYPE_ALIASES.get(v.lower(), v))
            )
            invalid_types = df[~df['product_type'].isin(self.VALID_PRODUCT_TYPES)]
            if not invalid_types.empty:
                invalid_rows = invalid_types.index.tolist()
                invalid_values = invalid_types['product_type'].unique().tolist()
                raise ValueError(
                    f"Invalid product_type values at rows {invalid_rows[:5]}: {invalid_values}. "
                    f"Valid values: {', '.join(self.VALID_PRODUCT_TYPES)}"
                )
        except Exception as e:
            if isinstance(e, ValueError):
                raise
            raise TypeError(f"product_type conversion failed: {str(e)}")
        
        # Convert ANP_growth column (percentage as float, treat nulls as 0)
        try:
            df['ANP_growth'] = pd.to_numeric(
                df['ANP_growth'], 
                errors='coerce'
            ).fillna(0.0)
        except Exception as e:
            raise TypeError(f"ANP_growth conversion failed: {str(e)}")
        
        # Convert GWP column (treat nulls as 0)
        try:
            df['GWP'] = pd.to_numeric(
                df['GWP'], 
                errors='coerce'
            ).fillna(0.0)
        except Exception as e:
            raise TypeError(f"GWP conversion failed: {str(e)}")
        
        # Validate and convert frequency column
        try:
            df['frequency'] = (
                df['frequency']
                .astype(str)
                .str.strip()
                .str.lower()
                .apply(lambda v: FREQUENCY_ALIASES.get(v, v))
            )
            invalid_freqs = df[~df['frequency'].isin(self.VALID_FREQUENCIES)]
            if not invalid_freqs.empty:
                invalid_rows = invalid_freqs.index.tolist()
                invalid_values = invalid_freqs['frequency'].unique().tolist()
                raise ValueError(
                    f"Invalid frequency values at rows {invalid_rows[:5]}: {invalid_values}. "
                    f"Valid values: {', '.join(self.VALID_FREQUENCIES)}"
                )
        except Exception as e:
            if isinstance(e, ValueError):
                raise
            raise TypeError(f"frequency conversion failed: {str(e)}")
        
        return df
