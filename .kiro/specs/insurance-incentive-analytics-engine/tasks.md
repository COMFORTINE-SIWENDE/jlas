# Implementation Plan: Insurance Incentive Analytics Engine

## Overview

This implementation plan breaks down the Insurance Incentive Analytics Engine into discrete coding tasks. The system is a FastAPI-based REST API that processes Excel files containing insurance policy data and generates comprehensive incentive analytics reports based on TUCHAPE KAZI 2026 rules.

The implementation follows a layered architecture approach:
1. **Schema Layer**: Define data models and validation rules
2. **Utility Layer**: Build parsing, validation, and file handling components
3. **Service Layer**: Implement business logic for aggregation, calculation, and reporting
4. **Router Layer**: Create API endpoints and request handling
5. **Testing**: Add property-based tests and integration tests

## Tasks

- [x] 1. Set up project structure and dependencies
  - Create directory structure: `app/schemas/`, `app/utils/`, `app/services/`, `app/routes/`
  - Update `pyproject.toml` with required dependencies: `hypothesis`, `pytest`, `pytest-cov`, `httpx`
  - Create `__init__.py` files in all package directories
  - _Requirements: 15.1, 15.2, 15.3, 15.4_

- [x] 2. Implement schema layer with Pydantic models
  - [x] 2.1 Create core domain models in `app/schemas/models.py`
    - Define `PolicyRecord`, `AgentMetrics`, `SMMetrics`, `HOAMetrics` models
    - Define `AgentIncentive`, `SMIncentive`, `LeadershipBoard` models
    - Add field validation with Pydantic constraints (ge=0, le=100, etc.)
    - _Requirements: 3.1, 3.2, 3.3, 3.5, 7.1, 7.2, 7.3, 9.1, 9.2, 9.3_

  - [x] 2.2 Create request/response models in `app/schemas/requests.py`
    - Define `WeeklyAnalyticsRequest` with start_date and end_date fields
    - Define `MonthlyAnalyticsRequest` with month OR (start_date AND end_date) validation
    - Add custom validator to ensure exactly one date parameter set is provided
    - Define `ErrorResponse` model for error handling
    - _Requirements: 11.3, 12.4_

- [x] 3. Implement Excel parser utility
  - [x] 3.1 Create `app/utils/parser.py` with ExcelParser class
    - Implement `parse_excel()` method to read uploaded Excel file into DataFrame
    - Implement `validate_columns()` to check for required columns
    - Implement `convert_types()` to convert Date, TOTAL_ANNUAL_PREM, and persistency columns
    - Handle percentage symbol removal from persistency columns
    - Raise descriptive errors for missing columns or type conversion failures
    - _Requirements: 1.1, 1.2, 1.4, 1.5, 1.6, 1.7, 13.3, 13.5_

  - [ ]* 3.2 Write property test for Excel parser
    - **Property 1: Column Validation Completeness**
    - **Validates: Requirements 1.2**

  - [ ]* 3.3 Write property test for date conversion
    - **Property 2: Date Conversion Consistency**
    - **Validates: Requirements 1.4**

  - [ ]* 3.4 Write property test for premium conversion
    - **Property 3: Premium Conversion with Null Handling**
    - **Validates: Requirements 1.5, 13.2**

  - [ ]* 3.5 Write property test for percentage parsing
    - **Property 4: Percentage String Parsing**
    - **Validates: Requirements 1.6**

- [x] 4. Implement date filtering utility
  - [x] 4.1 Create `app/utils/date_filter.py` with DateFilter class
    - Implement `filter_by_date_range()` to filter DataFrame by inclusive date range
    - Implement `filter_by_month()` to filter DataFrame by calendar month (YYYY-MM)
    - Validate that start_date ≤ end_date
    - Raise error when filtered dataset is empty
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 13.1_

  - [ ]* 4.2 Write property test for date range filtering
    - **Property 6: Date Range Filtering Correctness**
    - **Validates: Requirements 2.1, 2.3**

  - [ ]* 4.3 Write property test for month-based filtering
    - **Property 7: Month-Based Filtering Correctness**
    - **Validates: Requirements 2.2**

- [x] 5. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [x] 6. Implement data aggregator service
  - [x] 6.1 Create `app/services/aggregator.py` with DataAggregator class
    - Implement `aggregate_agent_metrics()` to group by Agent Code and compute NOP and ANP
    - Count unique V_POLICY_NO for NOP calculation
    - Sum TOTAL_ANNUAL_PREM for ANP calculation
    - Preserve sm and hoa associations for each agent
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 13.4_

  - [x] 6.2 Implement SM aggregation in DataAggregator
    - Implement `aggregate_sm_metrics()` to group by sm code
    - Sum NOP and ANP from all agents under each SM
    - _Requirements: 7.1, 7.2, 7.3_

  - [x] 6.3 Implement HOA aggregation in DataAggregator
    - Implement `aggregate_hoa_metrics()` to group by hoa code
    - Sum NOP and ANP from all agents under SMs belonging to each HOA
    - _Requirements: 9.1, 9.2, 9.3_

  - [ ]* 6.4 Write property test for agent grouping
    - **Property 8: Agent Grouping Preservation**
    - **Validates: Requirements 3.1**

  - [ ]* 6.5 Write property test for NOP counting
    - **Property 9: NOP Unique Policy Counting**
    - **Validates: Requirements 3.2, 13.4**

  - [ ]* 6.6 Write property test for ANP summation
    - **Property 10: ANP Summation Correctness**
    - **Validates: Requirements 3.3**

  - [ ]* 6.7 Write property test for agent hierarchy preservation
    - **Property 11: Agent Hierarchy Preservation**
    - **Validates: Requirements 3.5**

  - [ ]* 6.8 Write property test for SM grouping
    - **Property 16: SM Grouping Correctness**
    - **Validates: Requirements 7.1**

  - [ ]* 6.9 Write property test for SM NOP aggregation
    - **Property 17: SM NOP Aggregation**
    - **Validates: Requirements 7.2**

  - [ ]* 6.10 Write property test for SM ANP aggregation
    - **Property 18: SM ANP Aggregation**
    - **Validates: Requirements 7.3**

  - [ ]* 6.11 Write property test for HOA grouping
    - **Property 20: HOA Grouping Correctness**
    - **Validates: Requirements 9.1**

  - [ ]* 6.12 Write property test for HOA NOP aggregation
    - **Property 21: HOA NOP Aggregation Through Hierarchy**
    - **Validates: Requirements 9.2**

  - [ ]* 6.13 Write property test for HOA ANP aggregation
    - **Property 22: HOA ANP Aggregation Through Hierarchy**
    - **Validates: Requirements 9.3**

- [x] 7. Implement incentive calculator service
  - [x] 7.1 Create `app/services/calculator.py` with IncentiveCalculator class
    - Implement `calculate_agent_base_incentive()` applying Table 1 rules
    - Handle NOP = 0 case (return 0)
    - Handle NOP ≥ 1, ANP < 60k case (500 × NOP, max 5,000)
    - Handle NOP ≥ 1, 60k ≤ ANP < 120k case (750 × NOP, max 7,500)
    - Handle NOP ≥ 1, ANP ≥ 120k case (1,000 × NOP, max 10,000)
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5_

  - [x] 7.2 Implement persistency validation in IncentiveCalculator
    - Implement `validate_persistency()` to check 2025 persist ≥ 85 AND 2026 persist ≥ 90
    - Return status and remarks ("OK" or "Qualified but check on your persistency")
    - Do not reduce base incentive for low persistency
    - _Requirements: 5.1, 5.2, 5.3, 5.4_

  - [x] 7.3 Implement SM tier calculation in IncentiveCalculator
    - Implement `calculate_sm_incentive()` applying Table 2 rules
    - Check tiers A through F in order (highest to lowest)
    - Assign highest qualifying tier only
    - Return tier name and incentive amount (or None and 0 if no tier qualifies)
    - _Requirements: 8.1, 8.2, 8.3, 8.4, 8.5, 8.6, 8.7, 8.8_

  - [ ]* 7.4 Write property test for agent incentive tier calculation
    - **Property 12: Agent Incentive Tier Calculation**
    - **Validates: Requirements 4.1, 4.2, 4.3, 4.4, 4.5**

  - [ ]* 7.5 Write property test for persistency non-interference
    - **Property 13: Persistency Non-Interference**
    - **Validates: Requirements 5.3**

  - [ ]* 7.6 Write property test for SM tier assignment
    - **Property 19: SM Tier Assignment**
    - **Validates: Requirements 8.1, 8.2, 8.3, 8.4, 8.5, 8.6, 8.7**

- [x] 8. Implement leadership identification service
  - [x] 8.1 Create agent ranking utility in `app/services/calculator.py`
    - Implement `rank_agents()` to sort by NOP descending, then ANP descending
    - _Requirements: 6.1_

  - [x] 8.2 Implement leadership identification in IncentiveCalculator
    - Implement `identify_unit_leader()` for each SM unit (NOP ≥ 2, ANP ≥ 120k, bonus 1,000)
    - Implement `identify_branch_leader()` for each HOA branch (NOP ≥ 2, ANP ≥ 240k, bonus 2,000)
    - Implement `identify_national_leader()` nationally (NOP ≥ 2, ANP ≥ 360k, bonus 3,000)
    - Implement `identify_leaders()` to coordinate all leadership identification and accumulate bonuses
    - _Requirements: 6.2, 6.3, 6.4, 6.5, 6.6_

  - [ ]* 8.3 Write property test for agent ranking
    - **Property 14: Agent Ranking Consistency**
    - **Validates: Requirements 6.1**

  - [ ]* 8.4 Write property test for leadership identification
    - **Property 15: Leadership Identification and Bonus Accumulation**
    - **Validates: Requirements 6.2, 6.3, 6.4, 6.5**

- [x] 9. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [x] 10. Implement report generator utility
  - [x] 10.1 Create `app/utils/report_generator.py` with ReportGenerator class
    - Implement `generate_excel_report()` to create multi-sheet Excel workbook
    - Return BytesIO buffer containing Excel file
    - _Requirements: 1.8, 1.9, 10.6_

  - [x] 10.2 Implement Sheet 1: Agent Weekly Summary
    - Create `create_agent_summary_sheet()` method
    - Columns: Agent Code, SM, HOA, NOP, ANP, Base Incentive, Leadership Bonus, Total Incentive, Persistency Status, Remarks
    - Sort by Total Incentive descending
    - Apply formatting: bold headers, currency format for ANP/Incentive columns
    - _Requirements: 10.1, 10.7_

  - [x] 10.3 Implement Sheet 2: Leadership Board
    - Create `create_leadership_board_sheet()` method
    - Sections: Unit Leaders, Branch Leaders, National Leader
    - Columns: Agent Code, SM/HOA, NOP, ANP, Bonus Amount
    - _Requirements: 10.2_

  - [x] 10.4 Implement Sheet 3: SM Summary
    - Create `create_sm_summary_sheet()` method
    - Columns: SM Code, Total NOP, Total ANP, Tier, Incentive
    - Sort by Incentive descending
    - _Requirements: 10.3_

  - [x] 10.5 Implement Sheet 4: HOA Summary
    - Create `create_hoa_summary_sheet()` method
    - Columns: HOA Code, Total NOP, Total ANP
    - Sort by Total ANP descending
    - _Requirements: 10.4_

  - [x] 10.6 Implement Sheet 5: Raw Aggregation
    - Create `create_raw_aggregation_sheet()` method
    - Include all filtered records with computed fields for debugging
    - _Requirements: 10.5_

  - [ ]* 10.7 Write property test for analytics round-trip
    - **Property 5: Analytics Round-Trip Preservation**
    - **Validates: Requirements 1.9**

- [x] 11. Implement analytics orchestration service
  - [x] 11.1 Create `app/services/analytics_service.py` with AnalyticsService class
    - Implement `process_weekly_analytics()` to orchestrate the full pipeline
    - Parse Excel → Filter by date range → Aggregate metrics → Calculate incentives → Identify leaders → Generate report
    - Return BytesIO buffer with Excel report
    - _Requirements: 11.2, 14.1_

  - [x] 11.2 Implement monthly analytics processing
    - Implement `process_monthly_analytics()` to handle month or custom date range
    - Reuse same pipeline as weekly analytics with different date filtering
    - _Requirements: 12.2, 12.3_

  - [x] 11.3 Add error handling and logging
    - Wrap processing steps in try-except blocks
    - Log INFO for request start/completion
    - Log WARNING for persistency issues
    - Log ERROR for processing failures
    - Raise HTTPException with appropriate status codes (400 for validation, 500 for internal errors)
    - _Requirements: 1.3, 1.7, 2.4, 2.5, 13.1, 13.3, 13.5_

- [x] 12. Implement API router layer
  - [x] 12.1 Create `app/routes/analytics.py` with FastAPI router
    - Define APIRouter with prefix "/analyze"
    - _Requirements: 15.1_

  - [x] 12.2 Implement POST /analyze/weekly endpoint
    - Accept start_date, end_date as form fields
    - Accept file as UploadFile
    - Call AnalyticsService.process_weekly_analytics()
    - Return StreamingResponse with Excel file
    - Set Content-Disposition header with filename "weekly_analytics.xlsx"
    - _Requirements: 11.1, 11.2, 11.3, 11.4_

  - [x] 12.3 Implement POST /analyze/monthly endpoint
    - Accept month OR (start_date AND end_date) as form fields
    - Accept file as UploadFile
    - Validate that exactly one date parameter set is provided
    - Call AnalyticsService.process_monthly_analytics()
    - Return StreamingResponse with Excel file
    - Set Content-Disposition header with filename "monthly_analytics.xlsx"
    - _Requirements: 12.1, 12.2, 12.3, 12.4, 12.5_

  - [x] 12.4 Wire router into main FastAPI application
    - Update `app/main.py` to create FastAPI app instance
    - Include analytics router with app.include_router()
    - Add CORS middleware if needed for frontend integration
    - _Requirements: 15.1_

- [x] 13. Implement temporary file cleanup
  - [x] 13.1 Add cleanup logic in AnalyticsService
    - Ensure uploaded files are cleaned up after processing
    - Use try-finally blocks to guarantee cleanup even on errors
    - _Requirements: 14.2, 14.3_

- [x] 14. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ]* 15. Write integration tests for API endpoints
  - [ ]* 15.1 Create `app/test/integration/test_api_endpoints.py`
    - Test POST /analyze/weekly with valid inputs
    - Test POST /analyze/weekly with invalid date range
    - Test POST /analyze/weekly with missing columns
    - Test POST /analyze/monthly with month parameter
    - Test POST /analyze/monthly with start_date and end_date parameters
    - Test POST /analyze/monthly with invalid parameter combinations
    - Verify Excel file structure in responses
    - _Requirements: 11.1, 11.2, 11.3, 11.4, 12.1, 12.2, 12.3, 12.4, 12.5_

- [ ]* 16. Write unit tests for edge cases
  - [ ]* 16.1 Create `app/test/unit/test_edge_cases.py`
    - Test empty filtered dataset handling
    - Test null TOTAL_ANNUAL_PREM handling
    - Test invalid Date values
    - Test duplicate V_POLICY_NO handling
    - Test missing Agent Code, sm, or hoa values
    - _Requirements: 13.1, 13.2, 13.3, 13.4, 13.5_

- [x] 17. Final checkpoint - Ensure all tests pass
  - Run full test suite with `pytest --cov=app`
  - Verify coverage meets 80%+ for business logic
  - Ensure all property tests pass with 100 iterations
  - Ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Property tests validate universal correctness properties from the design document
- Unit tests validate specific examples and edge cases
- The implementation uses Python with FastAPI, pandas, openpyxl, and Hypothesis
- All property tests should run with minimum 100 iterations as specified in the design
