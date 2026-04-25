# Quick Start Guide

## Installation & Setup

```bash
# 1. Install dependencies
uv sync

# 2. Start the server
uv run python -m app.main
```

The API will be available at `http://localhost:8000`

## Testing the API

### Using the Interactive Docs

1. Open your browser to `http://localhost:8000/docs`
2. Click on `/analyze/weekly` or `/analyze/monthly`
3. Click "Try it out"
4. Fill in the parameters and upload your Excel file
5. Click "Execute"
6. Download the generated report

### Using curl

**Weekly Analytics:**
```bash
curl -X POST "http://localhost:8000/analyze/weekly" \
  -F "start_date=2026-01-01" \
  -F "end_date=2026-01-07" \
  -F "file=@input-file.xlsx" \
  -o weekly_report.xlsx
```

**Monthly Analytics (by month):**
```bash
curl -X POST "http://localhost:8000/analyze/monthly" \
  -F "month=2026-01" \
  -F "file=@input-file.xlsx" \
  -o monthly_report.xlsx
```

**Monthly Analytics (by date range):**
```bash
curl -X POST "http://localhost:8000/analyze/monthly" \
  -F "start_date=2026-01-01" \
  -F "end_date=2026-01-31" \
  -F "file=@input-file.xlsx" \
  -o monthly_report.xlsx
```

## Input File Requirements

Your Excel file must have these columns:
- Date (supports formats like "Jan 06,2026" or "2026-01-06")
- V_POLICY_NO
- TOTAL_ANNUAL_PREM
- Agent Code
- sm
- hoa
- 2025 persist
- 2026 persist

**Note:** The Date column can be in various formats. The parser will automatically detect and convert:
- `"Jan 06,2026"` (month abbreviation format)
- `"2026-01-06"` (ISO format)
- Other standard date formats

## Output

The API returns an Excel file with 5 sheets:
1. **Agent Weekly Summary** - Individual agent performance and incentives
2. **Leadership Board** - Top performers (Unit/Branch/National leaders)
3. **SM Summary** - Sales Manager performance and tier assignments
4. **HOA Summary** - Head of Agency performance metrics
5. **Raw Aggregation** - Debug view of all filtered records

## Example Workflow

1. Prepare your Excel file with policy data
2. Start the server: `uv run python -m app.main`
3. Open browser to `http://localhost:8000/docs`
4. Use the `/analyze/weekly` endpoint
5. Upload your file and specify date range
6. Download the generated analytics report
7. Review the multi-sheet Excel report

## Troubleshooting

**Missing columns error:**
- Ensure your Excel file has all required columns with exact names (case-sensitive)

**No records found error:**
- Check that your date range includes records in the Excel file
- Verify the Date column is properly formatted

**Type conversion error:**
- Ensure TOTAL_ANNUAL_PREM contains numeric values
- Persistency columns can have % symbols (they'll be removed automatically)

## Next Steps

- See `README.md` for detailed documentation
- Check `.kiro/specs/insurance-incentive-analytics-engine/` for requirements and design docs
- Review the TUCHAPE KAZI 2026 incentive rules in the README
