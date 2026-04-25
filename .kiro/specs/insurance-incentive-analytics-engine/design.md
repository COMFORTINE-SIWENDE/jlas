# Design Document: Insurance Incentive Analytics Engine

## Overview

The Insurance Incentive Analytics Engine is a FastAPI-based REST API system that processes Excel files containing insurance policy data and generates comprehensive incentive analytics reports. The system implements the TUCHAPE KAZI 2026 incentive rules, performing multi-level aggregations (agent, sales manager, head of agency), applying tier-based incentive calculations, identifying leadership bonuses, and generating multi-sheet Excel reports.

### Key Design Principles

1. **Stateless Architecture**: Each request is processed independently without persistent storage requirements
2. **Layered Architecture**: Clear separation between API layer, business logic, and utilities
3. **Data Pipeline**: Sequential processing flow from parsing → filtering → aggregation → calculation → report generation
4. **Validation-First**: Input validation at every stage to provide clear error messages
5. **Memory-Efficient**: Stream processing where possible, temporary file cleanup after response

### System Boundaries

**In Scope:**
- Excel file upload and parsing
- Date-based filtering (weekly/monthly)
- Multi-level aggregation (agent, SM, HOA)
- Incentive calculations per TUCHAPE KAZI 2026 rules
- Leadership identification and bonus allocation
- Multi-sheet Excel report generation
- RESTful API endpoints

**Out of Scope:**
- User authentication/authorization
- Persistent data storage
- Historical trend analysis
- Real-time data streaming
- Email notifications
- UI/frontend components

## Architecture

### High-Level Architecture

```mermaid
graph TB
    Client[Client Application]
    API[FastAPI Router Layer]
    Service[Business Logic Layer]
    Utils[Utility Layer]
    
    Client -->|HTTP POST| API
    API -->|Request Models| Service
    Service -->|Parser| Utils
    Service -->|Validator| Utils
    Service -->|Report Generator| Utils
    Service -->|Response| API
    API -->|Excel File| Client
    
    subgraph "Business Logic Layer"
        Service --> Parser[Excel Parser]
        Service --> Filter[Date Filter]
        Service --> Aggregator[Data Aggregator]
        Service --> Calculator[Incentive Calculator]
        Service --> Leadership[Leadership Identifier]
        Service --> Reporter[Report Generator]
    end
```

### Component Architecture

The system follows a layered architecture with clear separation of concerns:

**1. Router Layer (`app/routes/`)**
- Handles HTTP requests and responses
- Validates request parameters
- Manages file uploads
- Returns Excel file responses

**2. Service Layer (`app/services/`)**
- Implements business logic
- Orchestrates data processing pipeline
- Applies TUCHAPE KAZI 2026 rules
- Coordinates between components

**3. Utility Layer (`app/utils/`)**
- File I/O operations
- Data validation
- Excel formatting
- Helper functions

**4. Schema Layer (`app/schemas/`)**
- Pydantic models for request/response
- Data transfer objects
- Type definitions

### Data Flow Pipeline

```mermaid
sequenceDiagram
    participant Client
    participant Router
    participant Service
    participant Parser
    participant Filter
    participant Aggregator
    participant Calculator
    participant Reporter
    
    Client->>Router: POST /analyze/weekly (file, dates)
    Router->>Service: process_weekly_analytics()
    Service->>Parser: parse_excel(file)
    Parser-->>Service: DataFrame
    Service->>Filter: filter_by_date_range(df, start, end)
    Filter-->>Service: Filtered DataFrame
    Service->>Aggregator: aggregate_agent_metrics(df)
    Aggregator-->>Service: Agent Aggregations
    Service->>Calculator: calculate_agent_incentives(agg)
    Calculator-->>Service: Agent Incentives
    Service->>Calculator: calculate_sm_incentives(agg)
    Calculator-->>Service: SM Incentives
    Service->>Aggregator: aggregate_hoa_metrics(df)
    Aggregator-->>Service: HOA Aggregations
    Service->>Calculator: identify_leaders(agg)
    Calculator-->>Service: Leadership Bonuses
    Service->>Reporter: generate_excel_report(data)
    Reporter-->>Service: Excel BytesIO
    Service-->>Router: Excel File
    Router-->>Client: StreamingResponse (Excel)
```

## Components and Interfaces

### 1. Router Components

#### `/analyze/weekly` Endpoint

**Purpose**: Process weekly incentive analytics

**Request Model**:
```python
class WeeklyAnalyticsRequest(BaseModel):
    start_date: date
    end_date: date
    file: UploadFile
```

**Response**: Excel file (application/vnd.openxmlformats-officedocument.spreadsheetml.sheet)

**Error Responses**:
- 400: Invalid date range, missing columns, parsing errors
- 500: Internal processing errors

#### `/analyze/monthly` Endpoint

**Purpose**: Process monthly incentive analytics

**Request Model**:
```python
class MonthlyAnalyticsRequest(BaseModel):
    month: Optional[str] = None  # Format: "YYYY-MM"
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    file: UploadFile
```

**Response**: Excel file (application/vnd.openxmlformats-officedocument.spreadsheetml.sheet)

**Validation**: Exactly one of (month) OR (start_date AND end_date) must be provided

### 2. Service Components

#### ExcelParser

**Purpose**: Parse and validate uploaded Excel files

**Interface**:
```python
class ExcelParser:
    def parse_excel(self, file: UploadFile) -> pd.DataFrame:
        """
        Parse Excel file and validate structure.
        
        Returns:
            DataFrame with validated columns and types
            
        Raises:
            ValueError: Missing required columns
            TypeError: Type conversion failures
        """
        pass
    
    def validate_columns(self, df: pd.DataFrame) -> None:
        """Validate required columns exist"""
        pass
    
    def convert_types(self, df: pd.DataFrame) -> pd.DataFrame:
        """Convert columns to appropriate types"""
        pass
```

**Required Columns**:
- Date (datetime)
- V_POLICY_NO (string)
- TOTAL_ANNUAL_PREM (float)
- Agent Code (string)
- sm (string)
- hoa (string)
- 2025 persist (float, percentage)
- 2026 persist (float, percentage)

**Type Conversions**:
- Date → datetime64
- TOTAL_ANNUAL_PREM → float (handle nulls as 0)
- Persistency columns → float (remove % symbol, convert to decimal)

#### DateFilter

**Purpose**: Filter records by date range

**Interface**:
```python
class DateFilter:
    def filter_by_date_range(
        self, 
        df: pd.DataFrame, 
        start_date: date, 
        end_date: date
    ) -> pd.DataFrame:
        """
        Filter DataFrame by inclusive date range.
        
        Raises:
            ValueError: Invalid date range or empty result
        """
        pass
    
    def filter_by_month(self, df: pd.DataFrame, month: str) -> pd.DataFrame:
        """Filter DataFrame by calendar month (YYYY-MM)"""
        pass
```

#### DataAggregator

**Purpose**: Aggregate metrics at agent, SM, and HOA levels

**Interface**:
```python
class AgentMetrics(BaseModel):
    agent_code: str
    sm: str
    hoa: str
    nop: int
    anp: float
    persist_2025: float
    persist_2026: float

class SMMetrics(BaseModel):
    sm_code: str
    total_nop: int
    total_anp: float
    agents: List[str]

class HOAMetrics(BaseModel):
    hoa_code: str
    total_nop: int
    total_anp: float
    sms: List[str]

class DataAggregator:
    def aggregate_agent_metrics(self, df: pd.DataFrame) -> List[AgentMetrics]:
        """
        Group by Agent Code, compute NOP (unique V_POLICY_NO count) 
        and ANP (sum of TOTAL_ANNUAL_PREM).
        """
        pass
    
    def aggregate_sm_metrics(
        self, 
        agent_metrics: List[AgentMetrics]
    ) -> List[SMMetrics]:
        """
        Group by SM, sum NOP and ANP from agents.
        """
        pass
    
    def aggregate_hoa_metrics(
        self, 
        agent_metrics: List[AgentMetrics]
    ) -> List[HOAMetrics]:
        """
        Group by HOA, sum NOP and ANP from agents.
        """
        pass
```

#### IncentiveCalculator

**Purpose**: Apply TUCHAPE KAZI 2026 incentive rules

**Interface**:
```python
class AgentIncentive(BaseModel):
    agent_code: str
    base_incentive: float
    leadership_bonus: float
    total_incentive: float
    persistency_status: str
    remarks: str

class SMIncentive(BaseModel):
    sm_code: str
    tier: Optional[str]
    incentive: float

class IncentiveTier(Enum):
    A = ("A", 9, 800000, 6000)
    B = ("B", 7, 600000, 5000)
    C = ("C", 6, 500000, 4000)
    D = ("D", 5, 400000, 3000)
    E = ("E", 4, 300000, 2500)
    F = ("F", 3, 200000, 2000)

class IncentiveCalculator:
    def calculate_agent_base_incentive(
        self, 
        metrics: AgentMetrics
    ) -> float:
        """
        Apply Table 1 rules:
        - NOP ≥ 1, ANP < 60k: 500 × NOP (max 5,000)
        - NOP ≥ 1, 60k ≤ ANP < 120k: 750 × NOP (max 7,500)
        - NOP ≥ 1, ANP ≥ 120k: 1,000 × NOP (max 10,000)
        - NOP = 0: 0
        """
        pass
    
    def validate_persistency(self, metrics: AgentMetrics) -> tuple[str, str]:
        """
        Check if 2025 persist ≥ 85 AND 2026 persist ≥ 90.
        
        Returns:
            (status, remarks) tuple
        """
        pass
    
    def calculate_sm_incentive(self, metrics: SMMetrics) -> SMIncentive:
        """
        Apply Table 2 rules (highest qualifying tier only).
        """
        pass
    
    def identify_unit_leader(
        self, 
        agents: List[AgentMetrics], 
        sm: str
    ) -> Optional[str]:
        """
        Find top agent in unit where NOP ≥ 2 AND ANP ≥ 120k.
        Rank by NOP desc, then ANP desc.
        """
        pass
    
    def identify_branch_leader(
        self, 
        agents: List[AgentMetrics], 
        hoa: str
    ) -> Optional[str]:
        """
        Find top agent in branch where NOP ≥ 2 AND ANP ≥ 240k.
        """
        pass
    
    def identify_national_leader(
        self, 
        agents: List[AgentMetrics]
    ) -> Optional[str]:
        """
        Find top agent nationally where NOP ≥ 2 AND ANP ≥ 360k.
        """
        pass
```

**Incentive Calculation Algorithm**:

```python
def calculate_agent_base_incentive(nop: int, anp: float) -> float:
    if nop == 0:
        return 0.0
    
    if anp < 60000:
        return min(500 * nop, 5000)
    elif anp < 120000:
        return min(750 * nop, 7500)
    else:
        return min(1000 * nop, 10000)

def calculate_sm_tier(total_nop: int, total_anp: float) -> Optional[tuple[str, float]]:
    tiers = [
        ("A", 9, 800000, 6000),
        ("B", 7, 600000, 5000),
        ("C", 6, 500000, 4000),
        ("D", 5, 400000, 3000),
        ("E", 4, 300000, 2500),
        ("F", 3, 200000, 2000),
    ]
    
    for tier_name, min_nop, min_anp, incentive in tiers:
        if total_nop >= min_nop and total_anp >= min_anp:
            return (tier_name, incentive)
    
    return None

def rank_agents(agents: List[AgentMetrics]) -> List[AgentMetrics]:
    """Sort by NOP descending, then ANP descending"""
    return sorted(agents, key=lambda a: (-a.nop, -a.anp))
```

**Leadership Identification Algorithm**:

```python
def identify_leaders(
    agent_metrics: List[AgentMetrics]
) -> Dict[str, Dict[str, float]]:
    """
    Returns dict mapping agent_code to leadership bonuses.
    Agents can accumulate multiple bonuses.
    """
    bonuses = defaultdict(float)
    
    # Unit Leaders (by SM)
    for sm in unique_sms:
        unit_agents = [a for a in agent_metrics if a.sm == sm]
        eligible = [a for a in unit_agents if a.nop >= 2 and a.anp >= 120000]
        if eligible:
            leader = rank_agents(eligible)[0]
            bonuses[leader.agent_code] += 1000
    
    # Branch Leaders (by HOA)
    for hoa in unique_hoas:
        branch_agents = [a for a in agent_metrics if a.hoa == hoa]
        eligible = [a for a in branch_agents if a.nop >= 2 and a.anp >= 240000]
        if eligible:
            leader = rank_agents(eligible)[0]
            bonuses[leader.agent_code] += 2000
    
    # National Leader
    eligible = [a for a in agent_metrics if a.nop >= 2 and a.anp >= 360000]
    if eligible:
        leader = rank_agents(eligible)[0]
        bonuses[leader.agent_code] += 3000
    
    return bonuses
```

#### ReportGenerator

**Purpose**: Generate multi-sheet Excel reports

**Interface**:
```python
class ReportGenerator:
    def generate_excel_report(
        self,
        agent_incentives: List[AgentIncentive],
        sm_incentives: List[SMIncentive],
        hoa_metrics: List[HOAMetrics],
        leadership_board: Dict[str, List[str]],
        raw_data: pd.DataFrame
    ) -> BytesIO:
        """
        Generate multi-sheet Excel workbook.
        
        Returns:
            BytesIO buffer containing Excel file
        """
        pass
    
    def create_agent_summary_sheet(self, wb: Workbook, data: List[AgentIncentive]):
        """Sheet 1: Agent Weekly Summary"""
        pass
    
    def create_leadership_board_sheet(self, wb: Workbook, data: Dict[str, List[str]]):
        """Sheet 2: Leadership Board"""
        pass
    
    def create_sm_summary_sheet(self, wb: Workbook, data: List[SMIncentive]):
        """Sheet 3: SM Summary"""
        pass
    
    def create_hoa_summary_sheet(self, wb: Workbook, data: List[HOAMetrics]):
        """Sheet 4: HOA Summary"""
        pass
    
    def create_raw_aggregation_sheet(self, wb: Workbook, data: pd.DataFrame):
        """Sheet 5: Raw Aggregation"""
        pass
```

**Sheet Specifications**:

**Sheet 1: Agent Weekly Summary**
- Columns: Agent Code, SM, HOA, NOP, ANP, Base Incentive, Leadership Bonus, Total Incentive, Persistency Status, Remarks
- Sorted by Total Incentive descending

**Sheet 2: Leadership Board**
- Sections: Unit Leaders, Branch Leaders, National Leader
- Columns: Agent Code, SM/HOA, NOP, ANP, Bonus Amount

**Sheet 3: SM Summary**
- Columns: SM Code, Total NOP, Total ANP, Tier, Incentive
- Sorted by Incentive descending

**Sheet 4: HOA Summary**
- Columns: HOA Code, Total NOP, Total ANP
- Sorted by Total ANP descending

**Sheet 5: Raw Aggregation**
- All filtered records with computed fields
- Debug-level detail for verification

## Data Models

### Core Domain Models

```python
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date
from enum import Enum

# Input Models
class PolicyRecord(BaseModel):
    """Single policy record from Excel"""
    date: date
    v_policy_no: str
    total_annual_prem: float
    agent_code: str
    sm: str
    hoa: str
    persist_2025: float  # 0-100 scale
    persist_2026: float  # 0-100 scale

# Aggregation Models
class AgentMetrics(BaseModel):
    agent_code: str
    sm: str
    hoa: str
    nop: int = Field(ge=0, description="Number of unique policies")
    anp: float = Field(ge=0, description="Annual premium sum")
    persist_2025: float = Field(ge=0, le=100)
    persist_2026: float = Field(ge=0, le=100)

class SMMetrics(BaseModel):
    sm_code: str
    total_nop: int = Field(ge=0)
    total_anp: float = Field(ge=0)
    agent_count: int = Field(ge=0)

class HOAMetrics(BaseModel):
    hoa_code: str
    total_nop: int = Field(ge=0)
    total_anp: float = Field(ge=0)
    sm_count: int = Field(ge=0)

# Incentive Models
class AgentIncentive(BaseModel):
    agent_code: str
    sm: str
    hoa: str
    nop: int
    anp: float
    base_incentive: float = Field(ge=0)
    leadership_bonus: float = Field(ge=0)
    total_incentive: float = Field(ge=0)
    persistency_status: str  # "OK" or "Check Persistency"
    remarks: str

class SMIncentive(BaseModel):
    sm_code: str
    total_nop: int
    total_anp: float
    tier: Optional[str] = None  # A-F or None
    incentive: float = Field(ge=0)

class LeadershipBoard(BaseModel):
    unit_leaders: List[tuple[str, str, float]]  # (agent_code, sm, bonus)
    branch_leaders: List[tuple[str, str, float]]  # (agent_code, hoa, bonus)
    national_leader: Optional[tuple[str, float]]  # (agent_code, bonus)

# Request/Response Models
class WeeklyAnalyticsRequest(BaseModel):
    start_date: date
    end_date: date

class MonthlyAnalyticsRequest(BaseModel):
    month: Optional[str] = Field(None, pattern=r"^\d{4}-\d{2}$")
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    
    @validator('*')
    def validate_date_params(cls, v, values):
        """Ensure exactly one of (month) OR (start_date AND end_date)"""
        month = values.get('month')
        start = values.get('start_date')
        end = values.get('end_date')
        
        if month and (start or end):
            raise ValueError("Provide either 'month' OR 'start_date' and 'end_date', not both")
        if not month and not (start and end):
            raise ValueError("Must provide either 'month' OR both 'start_date' and 'end_date'")
        
        return v

class ErrorResponse(BaseModel):
    error: str
    details: Optional[dict] = None
```

### Database Schema

**Not Applicable**: System operates statelessly without persistent storage.

### File Format Specifications

**Input Excel Format**:
- File extension: .xlsx
- Required sheet: First sheet (name agnostic)
- Required columns (case-sensitive):
  - Date
  - V_POLICY_NO
  - TOTAL_ANNUAL_PREM
  - Agent Code
  - sm
  - hoa
  - 2025 persist
  - 2026 persist

**Output Excel Format**:
- File extension: .xlsx
- 5 sheets as specified in Components section
- Column headers: Bold, size 11, Arial
- Data rows: Size 10, Arial
- Number formatting: Currency for ANP/Incentive columns, Integer for NOP

## Error Handling

### Error Categories

**1. Validation Errors (HTTP 400)**
- Missing required columns
- Invalid date formats
- Invalid date ranges (start > end)
- Empty filtered dataset
- Missing required request parameters
- Type conversion failures

**2. Processing Errors (HTTP 500)**
- Excel file corruption
- Memory allocation failures
- Unexpected data structure issues

### Error Response Format

```python
{
    "error": "Brief error message",
    "details": {
        "field": "specific_field_name",
        "value": "problematic_value",
        "expected": "expected_format_or_type"
    }
}
```

### Error Handling Strategy

**1. Input Validation Layer**
```python
def validate_excel_structure(df: pd.DataFrame) -> None:
    required_columns = [
        "Date", "V_POLICY_NO", "TOTAL_ANNUAL_PREM",
        "Agent Code", "sm", "hoa", "2025 persist", "2026 persist"
    ]
    missing = set(required_columns) - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")
```

**2. Type Conversion Layer**
```python
def safe_convert_types(df: pd.DataFrame) -> pd.DataFrame:
    try:
        df['Date'] = pd.to_datetime(df['Date'])
    except Exception as e:
        raise TypeError(f"Date conversion failed: {e}")
    
    try:
        df['TOTAL_ANNUAL_PREM'] = pd.to_numeric(
            df['TOTAL_ANNUAL_PREM'], 
            errors='coerce'
        ).fillna(0)
    except Exception as e:
        raise TypeError(f"TOTAL_ANNUAL_PREM conversion failed: {e}")
    
    # Similar for persistency columns
    return df
```

**3. Business Logic Layer**
```python
def filter_by_date_range(
    df: pd.DataFrame, 
    start: date, 
    end: date
) -> pd.DataFrame:
    if start > end:
        raise ValueError(f"start_date ({start}) cannot be after end_date ({end})")
    
    filtered = df[(df['Date'] >= start) & (df['Date'] <= end)]
    
    if filtered.empty:
        raise ValueError(
            f"No records found for date range {start} to {end}"
        )
    
    return filtered
```

**4. API Layer Error Handling**
```python
@router.post("/analyze/weekly")
async def analyze_weekly(
    start_date: date,
    end_date: date,
    file: UploadFile
):
    try:
        # Process request
        result = service.process_weekly_analytics(file, start_date, end_date)
        return StreamingResponse(
            result,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename=weekly_analytics.xlsx"}
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except TypeError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")
```

### Logging Strategy

```python
import logging

logger = logging.getLogger(__name__)

# Log levels:
# - INFO: Request received, processing started/completed
# - WARNING: Persistency issues, missing optional data
# - ERROR: Processing failures, unexpected exceptions
# - DEBUG: Detailed aggregation results, intermediate calculations

# Example usage:
logger.info(f"Processing weekly analytics: {start_date} to {end_date}")
logger.warning(f"Agent {agent_code} has low persistency: {persist_2025}%")
logger.error(f"Failed to parse Excel file: {e}", exc_info=True)
logger.debug(f"Agent metrics: {agent_metrics}")
```

## Testing Strategy

### Testing Approach

The system will use a **dual testing approach**:

1. **Unit Tests**: Verify specific examples, edge cases, and error conditions
2. **Property-Based Tests**: Verify universal properties across randomized inputs using Hypothesis

Property-based tests will run with a minimum of 100 iterations to ensure comprehensive coverage of the input space.

### Unit Testing

**Focus Areas**:
- Specific incentive calculation examples from TUCHAPE KAZI 2026 tables
- Edge cases (empty datasets, boundary values, tie-breaking)
- Error conditions (missing columns, invalid dates, type conversion failures)
- Integration points (API endpoints, file upload/download)

**Test Structure**:
```python
# Example unit tests
def test_agent_incentive_tier_1():
    """NOP=3, ANP=50000 → 500×3=1500"""
    assert calculate_agent_base_incentive(3, 50000) == 1500

def test_agent_incentive_cap():
    """NOP=15, ANP=50000 → 500×15=7500, capped at 5000"""
    assert calculate_agent_base_incentive(15, 50000) == 5000

def test_sm_tier_a():
    """NOP=10, ANP=850000 → Tier A, 6000"""
    tier, incentive = calculate_sm_tier(10, 850000)
    assert tier == "A"
    assert incentive == 6000

def test_empty_filtered_dataset():
    """Should raise ValueError when no records in date range"""
    with pytest.raises(ValueError, match="No records found"):
        filter_by_date_range(df, date(2026, 1, 1), date(2026, 1, 7))
```

### Property-Based Testing

**Library**: Hypothesis (Python)

**Configuration**: Minimum 100 iterations per property test

**Property Test Structure**:
```python
from hypothesis import given, strategies as st

# Each property test references its design document property
# Tag format: Feature: insurance-incentive-analytics-engine, Property {number}: {property_text}
```

### Test Coverage Goals

- **Unit Test Coverage**: 80%+ line coverage for business logic
- **Property Test Coverage**: All correctness properties from design document
- **Integration Test Coverage**: All API endpoints with valid and invalid inputs
- **Edge Case Coverage**: Boundary values, empty datasets, null handling

### Testing Tools

- **pytest**: Test runner and framework
- **Hypothesis**: Property-based testing library
- **pytest-cov**: Coverage reporting
- **httpx**: API endpoint testing
- **openpyxl**: Excel file validation in tests

### Test Organization

```
app/
  test/
    unit/
      test_parser.py
      test_aggregator.py
      test_calculator.py
      test_report_generator.py
    property/
      test_properties.py
    integration/
      test_api_endpoints.py
    fixtures/
      sample_data.xlsx
      expected_outputs.xlsx
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Column Validation Completeness

*For any* DataFrame with a subset of required columns, the parser SHALL identify all missing columns from the set {Date, V_POLICY_NO, TOTAL_ANNUAL_PREM, Agent Code, sm, hoa, 2025 persist, 2026 persist}.

**Validates: Requirements 1.2**

### Property 2: Date Conversion Consistency

*For any* valid date string in the Date column, the parser SHALL successfully convert it to datetime format, and for any invalid date string, the parser SHALL raise a type conversion error.

**Validates: Requirements 1.4**

### Property 3: Premium Conversion with Null Handling

*For any* numeric or null value in TOTAL_ANNUAL_PREM column, the parser SHALL convert numeric values to float and treat null values as 0.0.

**Validates: Requirements 1.5, 13.2**

### Property 4: Percentage String Parsing

*For any* string in persistency columns (with or without % symbol), the parser SHALL remove the % symbol if present and convert to float decimal representation.

**Validates: Requirements 1.6**

### Property 5: Analytics Round-Trip Preservation

*For any* valid analytics result (agent incentives, SM incentives, HOA metrics, leadership board), writing to Excel format and parsing back SHALL produce equivalent data structures.

**Validates: Requirements 1.9**

### Property 6: Date Range Filtering Correctness

*For any* DataFrame and any valid date range [start_date, end_date], the filtered result SHALL contain only records where Date falls within the inclusive range, and all records within that range SHALL be included.

**Validates: Requirements 2.1, 2.3**

### Property 7: Month-Based Filtering Correctness

*For any* DataFrame and any calendar month (YYYY-MM), the filtered result SHALL contain only records where Date falls within that calendar month.

**Validates: Requirements 2.2**

### Property 8: Agent Grouping Preservation

*For any* DataFrame of policy records, grouping by Agent Code SHALL produce groups where all records in each group have the same Agent Code value.

**Validates: Requirements 3.1**

### Property 9: NOP Unique Policy Counting

*For any* set of policy records for an agent, NOP SHALL equal the count of unique V_POLICY_NO values, regardless of duplicates.

**Validates: Requirements 3.2, 13.4**

### Property 10: ANP Summation Correctness

*For any* set of policy records for an agent, ANP SHALL equal the sum of all TOTAL_ANNUAL_PREM values for that agent.

**Validates: Requirements 3.3**

### Property 11: Agent Hierarchy Preservation

*For any* agent aggregation, the sm and hoa associations from the source records SHALL be preserved in the aggregated agent metrics.

**Validates: Requirements 3.5**

### Property 12: Agent Incentive Tier Calculation

*For any* agent with NOP and ANP values, the base incentive SHALL be calculated as:
- If NOP = 0: 0
- If NOP ≥ 1 and ANP < 60,000: min(500 × NOP, 5,000)
- If NOP ≥ 1 and 60,000 ≤ ANP < 120,000: min(750 × NOP, 7,500)
- If NOP ≥ 1 and ANP ≥ 120,000: min(1,000 × NOP, 10,000)

And exactly one of these formulas SHALL apply.

**Validates: Requirements 4.1, 4.2, 4.3, 4.4, 4.5**

### Property 13: Persistency Non-Interference

*For any* agent with persistency values below thresholds (2025 persist < 85 OR 2026 persist < 90), the calculated base incentive SHALL remain unchanged from the value calculated by the incentive tier formula.

**Validates: Requirements 5.3**

### Property 14: Agent Ranking Consistency

*For any* list of agents, ranking by NOP descending then ANP descending SHALL produce a deterministic ordering where for any two agents A and B, if A ranks higher than B, then either A.nop > B.nop OR (A.nop = B.nop AND A.anp > B.anp).

**Validates: Requirements 6.1**

### Property 15: Leadership Identification and Bonus Accumulation

*For any* population of agents grouped by organizational hierarchy (SM units, HOA branches, national):
- The top-ranked agent in each SM unit meeting NOP ≥ 2 AND ANP ≥ 120,000 SHALL receive +1,000 bonus
- The top-ranked agent in each HOA branch meeting NOP ≥ 2 AND ANP ≥ 240,000 SHALL receive +2,000 bonus
- The top-ranked agent nationally meeting NOP ≥ 2 AND ANP ≥ 360,000 SHALL receive +3,000 bonus
- Agents qualifying at multiple levels SHALL accumulate all applicable bonuses

**Validates: Requirements 6.2, 6.3, 6.4, 6.5**

### Property 16: SM Grouping Correctness

*For any* set of agent metrics, grouping by sm code SHALL produce groups where all agents in each group have the same sm value.

**Validates: Requirements 7.1**

### Property 17: SM NOP Aggregation

*For any* SM with a set of agents, the SM's Total NOP SHALL equal the sum of NOP values from all agents under that SM.

**Validates: Requirements 7.2**

### Property 18: SM ANP Aggregation

*For any* SM with a set of agents, the SM's Total ANP SHALL equal the sum of ANP values from all agents under that SM.

**Validates: Requirements 7.3**

### Property 19: SM Tier Assignment

*For any* SM with Total NOP and Total ANP values, the tier assignment SHALL select the highest qualifying tier from {A, B, C, D, E, F} based on the criteria:
- Tier A: NOP ≥ 9 AND ANP ≥ 800,000 → 6,000
- Tier B: NOP ≥ 7 AND ANP ≥ 600,000 → 5,000
- Tier C: NOP ≥ 6 AND ANP ≥ 500,000 → 4,000
- Tier D: NOP ≥ 5 AND ANP ≥ 400,000 → 3,000
- Tier E: NOP ≥ 4 AND ANP ≥ 300,000 → 2,500
- Tier F: NOP ≥ 3 AND ANP ≥ 200,000 → 2,000

And exactly one tier SHALL be assigned (or none if no criteria met).

**Validates: Requirements 8.1, 8.2, 8.3, 8.4, 8.5, 8.6, 8.7**

### Property 20: HOA Grouping Correctness

*For any* set of agent metrics, grouping by hoa code SHALL produce groups where all agents in each group have the same hoa value.

**Validates: Requirements 9.1**

### Property 21: HOA NOP Aggregation Through Hierarchy

*For any* HOA with a set of agents (through SM associations), the HOA's Total NOP SHALL equal the sum of NOP values from all agents whose SM belongs to that HOA.

**Validates: Requirements 9.2**

### Property 22: HOA ANP Aggregation Through Hierarchy

*For any* HOA with a set of agents (through SM associations), the HOA's Total ANP SHALL equal the sum of ANP values from all agents whose SM belongs to that HOA.

**Validates: Requirements 9.3**

