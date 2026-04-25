# Frontend User Guide

## Accessing the Application

1. **Start the server:**
   ```bash
   uv run python -m app.main
   ```

2. **Open your browser:**
   ```
   http://localhost:8000
   ```

## Using the Web Interface

### Step 1: Upload Excel File

**Option A: Click to Upload**
- Click the "📁 Choose Excel File" button
- Select your Excel file (.xlsx or .xls)
- File name will appear below the button

**Option B: Drag & Drop**
- Drag your Excel file from your computer
- Drop it onto the upload area
- File name will appear automatically

### Step 2: Select Date Range

- **Start Date**: Select the beginning of your analysis period
- **End Date**: Select the end of your analysis period
- Default: January 1-31, 2026

### Step 3: Analyze

- Click the "🚀 Analyze Incentives" button
- Wait for processing (usually < 1 second)
- A loading spinner will appear

### Step 4: View Results

Once analysis is complete, you'll see:
- ✅ Analysis Complete message
- 📊 Statistics summary:
  - Report Generated status
  - File Size
  - Number of Sheets (5)
  - Status

### Step 5: Download Report

- Click the "⬇️ Download Excel Report" button
- Excel file will download to your computer
- Filename format: `incentive_report_YYYY-MM-DD.xlsx`

## Report Contents

The downloaded Excel file contains 5 sheets:

### Sheet 1: Agent Weekly Summary
- Individual agent performance
- Base incentives
- Leadership bonuses (if qualified and persistency passed)
- Persistency status
- Remarks

### Sheet 2: Leadership Board
- Unit Leaders (by Sales Manager)
- Branch Leaders (by Head of Agency)
- National Leader

### Sheet 3: SM Summary
- Sales Manager performance
- Tier assignments (A-F)
- SM incentives

### Sheet 4: HOA Summary
- Head of Agency performance
- Total NOP and ANP

### Sheet 5: Raw Aggregation
- All filtered policy records
- Debug information

## Understanding the Results

### Agent Incentives

**Base Incentive:**
- Calculated from NOP and ANP
- 3 tiers: 500×NOP, 750×NOP, or 1,000×NOP
- Caps: 5,000, 7,500, or 10,000

**Leadership Bonus:**
- Only awarded to TOP agent in each category
- Requires persistency check:
  - ✅ **Passed**: Bonus awarded
  - ⚠️ **Failed**: "Qualified but check on your persistency" (no bonus)

**Persistency Requirements:**
- 2025 persist ≥ 85%
- 2026 persist ≥ 90%

### Remarks Column

**Possible remarks:**
1. `""` (empty) - Good persistency, no leadership
2. `"Qualified but check on your persistency"` - Low persistency, no leadership
3. `"Leadership: Unit Leader - Award extra cash"` - Top agent, good persistency, bonus awarded
4. `"Leadership: Unit Leader (check persistency)"` - Top agent, low persistency, no bonus
5. `"Qualified but check on your persistency; Leadership: Unit Leader (check persistency)"` - Low persistency for both base and leadership

## Troubleshooting

### Error: "No records found for date range"
- Check that your Excel file has data in the selected date range
- Verify the Date column format in your Excel file

### Error: "Missing required columns"
- Ensure your Excel file has all required columns:
  - Date, V_POLICY_NO, TOTAL_ANNUAL_PREM
  - Agent Code, sm, hoa
  - 2025 persist, 2026 persist

### Error: "Invalid file type"
- Only .xlsx and .xls files are supported
- Re-save your file in Excel format

### File Upload Not Working
- Check file size (should be reasonable, < 10MB)
- Try refreshing the page
- Check browser console for errors (F12)

## Tips

1. **Date Format**: The system handles various date formats automatically
2. **Numeric Codes**: Agent Code, sm, and hoa can be numbers - they'll be converted to strings
3. **Persistency**: Can include % symbols - they'll be removed automatically
4. **Multiple Analyses**: You can run multiple analyses without refreshing the page

## Technical Details

- **Frontend**: Pure HTML/CSS/JavaScript (no frameworks)
- **Backend**: FastAPI + Pandas
- **Processing**: In-memory (no database)
- **Security**: Stateless, no data stored
- **Performance**: < 1 second for typical datasets (100-500 records)

## Support

For issues or questions:
1. Check the error message displayed
2. Review the UPDATES.md file for recent changes
3. Check the README.md for detailed documentation
4. Review the TEST_RESULTS.md for expected behavior
