# Insurance Incentive Analytics Engine

FastAPI + Pandas analytics engine for processing insurance policy data and computing incentive analytics based on TUCHAPE KAZI 2026 rules.

## Features

- **Excel File Processing**: Upload and parse Excel files with insurance policy data
- **Multi-Level Aggregation**: Agent, Sales Manager (SM), and Head of Agency (HOA) metrics
- **Incentive Calculations**: 
  - Agent base incentives (3-tier structure based on NOP and ANP)
  - SM incentives (6-tier structure: A-F)
  - Leadership bonuses (Unit, Branch, National leaders)
- **Persistency Validation**: Automatic flagging of agents with low persistency
- **Multi-Sheet Excel Reports**: Comprehensive analytics reports with 5 sheets
- **RESTful API**: Weekly and monthly analytics endpoints

## Architecture

The system follows a layered architecture:

```
app/
├── schemas/          # Pydantic models for data validation
├── utils/            # Parsing, filtering, and report generation
├── services/         # Business logic (aggregation, calculation)
├── routes/           # API endpoints
└── main.py          # FastAPI application
```

## Installation

### Prerequisites

- Python 3.12+
- uv (Python package manager)

### Setup

```bash
# Install dependencies
uv sync

# Run the application
uv run python -m app.main
```

The API will be available at `http://localhost:8000`

## API Endpoints

### POST /analyze/weekly

Process weekly analytics for a date range.

**Parameters:**
- `start_date` (form field): Start date in YYYY-MM-DD format
- `end_date` (form field): End date in YYYY-MM-DD format
- `file` (file upload): Excel file with policy data

**Response:** Excel file with analytics report

**Example:**
```bash
curl -X POST "http://localhost:8000/analyze/weekly" \
  -F "start_date=2026-01-01" \
  -F "end_date=2026-01-07" \
  -F "file=@input-file.xlsx" \
  -o weekly_report.xlsx
```

### POST /analyze/monthly

Process monthly analytics for a calendar month or custom date range.

**Parameters:**
- `month` (form field, optional): Month in YYYY-MM format
- `start_date` (form field, optional): Start date in YYYY-MM-DD format
- `end_date` (form field, optional): End date in YYYY-MM-DD format
- `file` (file upload): Excel file with policy data

**Note:** Provide either `month` OR (`start_date` AND `end_date`), not both.

**Response:** Excel file with analytics report

**Example (by month):**
```bash
curl -X POST "http://localhost:8000/analyze/monthly" \
  -F "month=2026-01" \
  -F "file=@input-file.xlsx" \
  -o monthly_report.xlsx
```

**Example (by date range):**
```bash
curl -X POST "http://localhost:8000/analyze/monthly" \
  -F "start_date=2026-01-01" \
  -F "end_date=2026-01-31" \
  -F "file=@input-file.xlsx" \
  -o monthly_report.xlsx
```

## Input Excel Format

The input Excel file must contain the following columns:

| Column Name | Type | Description |
|------------|------|-------------|
| Date | Date | Policy date |
| V_POLICY_NO | String | Unique policy number |
| TOTAL_ANNUAL_PREM | Float | Annual premium amount |
| Agent Code | String | Agent identifier |
| sm | String | Sales Manager code |
| hoa | String | Head of Agency code |
| 2025 persist | Float/String | 2025 persistency (can include % symbol) |
| 2026 persist | Float/String | 2026 persistency (can include % symbol) |

## Output Excel Format

The generated report contains 5 sheets:

### Sheet 1: Agent Weekly Summary
- Agent Code, SM, HOA, NOP, ANP
- Base Incentive, Leadership Bonus, Total Incentive
- Persistency Status, Remarks

### Sheet 2: Leadership Board
- Unit Leaders (by SM)
- Branch Leaders (by HOA)
- National Leader

### Sheet 3: SM Summary
- SM Code, Total NOP, Total ANP
- Tier (A-F), Incentive

### Sheet 4: HOA Summary
- HOA Code, Total NOP, Total ANP

### Sheet 5: Raw Aggregation
- Debug view with all filtered records

## TUCHAPE KAZI 2026 Incentive Rules

### Agent Base Incentives (Table 1)

| NOP | ANP Range | Incentive | Cap |
|-----|-----------|-----------|-----|
| ≥1 | < 60,000 | 500 × NOP | 5,000 |
| ≥1 | 60,000 - 119,999 | 750 × NOP | 7,500 |
| ≥1 | ≥ 120,000 | 1,000 × NOP | 10,000 |

### Leadership Bonuses

| Level | Criteria | Bonus |
|-------|----------|-------|
| Unit Leader | NOP ≥ 2 AND ANP ≥ 120,000 | 1,000 |
| Branch Leader | NOP ≥ 2 AND ANP ≥ 240,000 | 2,000 |
| National Leader | NOP ≥ 2 AND ANP ≥ 360,000 | 3,000 |

*Note: Bonuses are cumulative if an agent qualifies for multiple levels.*

### SM Incentives (Table 2)

| Tier | NOP | ANP | Incentive |
|------|-----|-----|-----------|
| A | ≥9 | ≥800,000 | 6,000 |
| B | ≥7 | ≥600,000 | 5,000 |
| C | ≥6 | ≥500,000 | 4,000 |
| D | ≥5 | ≥400,000 | 3,000 |
| E | ≥4 | ≥300,000 | 2,500 |
| F | ≥3 | ≥200,000 | 2,000 |

*Note: Only the highest qualifying tier is assigned.*

### Persistency Validation

Agents must meet:
- 2025 persist ≥ 85%
- 2026 persist ≥ 90%

If not met, the agent receives a remark: "Qualified but check on your persistency" (incentive is NOT reduced).

## Development

### Project Structure

```
.
├── app/
│   ├── schemas/          # Data models
│   │   ├── models.py     # Core domain models
│   │   └── requests.py   # Request/response models
│   ├── utils/            # Utilities
│   │   ├── parser.py     # Excel parser
│   │   ├── date_filter.py # Date filtering
│   │   └── report_generator.py # Excel report generation
│   ├── services/         # Business logic
│   │   ├── aggregator.py # Data aggregation
│   │   ├── calculator.py # Incentive calculation
│   │   └── analytics_service.py # Pipeline orchestration
│   ├── routes/           # API endpoints
│   │   └── analytics.py  # Analytics routes
│   └── main.py          # FastAPI app
├── .kiro/
│   └── specs/           # Specification documents
├── pyproject.toml       # Project dependencies
└── README.md           # This file
```

### Running Tests

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=app

# Run specific test file
uv run pytest app/test/unit/test_calculator.py
```

### API Documentation

Once the server is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Technical Details

- **Framework**: FastAPI 0.136+
- **Data Processing**: Pandas 3.0+
- **Excel Handling**: OpenPyXL 3.1+
- **Testing**: Pytest 8.0+, Hypothesis 6.100+ (property-based testing)
- **Python Version**: 3.12+

## Stateless Design

The system operates statelessly:
- No database required
- Temporary file handling with automatic cleanup
- Each request is processed independently
- Horizontal scaling ready

## Error Handling

The API returns appropriate HTTP status codes:
- **200**: Success
- **400**: Validation errors (missing columns, invalid dates, etc.)
- **500**: Internal server errors

Error responses include descriptive messages to help diagnose issues.

## License

Copyright © 2026 JLAS Insurance Analytics

## Support

For issues or questions, please contact the development team.
