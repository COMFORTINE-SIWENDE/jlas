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

- [ ] 18. Implement enhanced input parsing for new columns
  - [ ] 18.1 Update ExcelParser to validate new columns
    - Add validation for vintage, product_type, ANP_growth, GWP, frequency columns
    - Convert vintage to float (years)
    - Validate product_type values are one of {Conventional, Faida, Faida SP, Risk}
    - Convert ANP_growth to float (percentage)
    - Convert GWP to float
    - Validate frequency values are one of {annual, single, regular}
    - _Requirements: 16.1, 16.2, 16.3, 16.4, 16.5, 16.6, 16.7, 16.8_

  - [ ]* 18.2 Write property test for product type validation
    - **Property 31: Product Type Validation**
    - **Validates: Requirements 16.3**

  - [ ]* 18.3 Write property test for vintage conversion
    - **Property 32: Vintage Conversion Consistency**
    - **Validates: Requirements 16.2**

  - [ ]* 18.4 Write property test for ANP growth conversion
    - **Property 33: ANP Growth Conversion Consistency**
    - **Validates: Requirements 16.4**

  - [ ]* 18.5 Write property test for frequency validation
    - **Property 34: Frequency Validation**
    - **Validates: Requirements 16.6**

- [ ] 19. Implement weekly agent awards calculation
  - [ ] 19.1 Create weekly awards calculator in IncentiveCalculator
    - Implement `calculate_weekly_award()` applying ANP tier rules (no vintage check)
    - Handle ANP < 60k case (500 KSH, max 5,000)
    - Handle ANP 60k-119,999 case (750 KSH, max 7,500)
    - Handle ANP ≥ 120k case (1,000 KSH, max 10,000)
    - _Requirements: 17.2, 17.3, 17.4, 17.5_

  - [ ] 19.2 Implement weekly leadership bonuses in IncentiveCalculator
    - Implement `identify_weekly_unit_leader()` for each SM unit (NOP ≥ 2, ANP ≥ 120k, bonus 1,000)
    - Implement `identify_weekly_branch_leader()` for each HOA branch (NOP ≥ 2, ANP ≥ 240k, bonus 2,000)
    - Implement `identify_weekly_national_leader()` nationally (NOP ≥ 2, ANP ≥ 360k, bonus 3,000)
    - Implement `identify_weekly_leaders()` to coordinate all leadership identification and accumulate bonuses
    - _Requirements: 18.1, 18.2, 18.3, 18.4, 18.5_

  - [ ]* 19.3 Write property test for weekly award tier calculation
    - **Property 35: Weekly Award Tier Calculation**
    - **Validates: Requirements 17.2, 17.3, 17.4**

  - [ ]* 19.4 Write property test for weekly leadership bonus accumulation
    - **Property 36: Weekly Leadership Bonus Accumulation**
    - **Validates: Requirements 18.1, 18.2, 18.3, 18.5**

- [ ] 20. Implement monthly NOPS category awards
  - [ ] 20.1 Create NOPS awards calculator for Conventional product
    - Implement `calculate_nops_award_conventional()` with vintage-based tiers
    - Handle vintage < 1 year, min 2 NOPS (1,000 KSH)
    - Handle vintage < 1 year, min 4 NOPS (2,000 KSH)
    - Handle no vintage check, min 5 NOPS (3,000 KSH)
    - Implement leadership bonuses for Unit (min 4 NOPS, 200k ANP, +1,000), Branch (min 5 NOPS, 250k ANP, +2,000), National (min 6 NOPS, 300k ANP, +3,000)
    - _Requirements: 19.1, 19.2, 19.3, 19.4, 19.5, 19.6, 19.7_

  - [ ] 20.2 Create NOPS awards calculator for Faida & Faida SP products
    - Implement `calculate_nops_award_faida()` with vintage-based tiers
    - Handle vintage < 1 year, min 2 NOPS (500 KSH)
    - Handle vintage < 1 year, min 4 NOPS (1,000 KSH)
    - Handle no vintage check, min 5 NOPS (1,500 KSH)
    - Implement leadership bonuses for Unit (min 4 NOPS, 240k ANP, +1,000), Branch (min 5 NOPS, 300k ANP, +2,000), National (min 6 NOPS, 360k ANP, +3,000)
    - _Requirements: 20.1, 20.2, 20.3, 20.4, 20.5, 20.6, 20.7_

  - [ ] 20.3 Create NOPS awards calculator for Risk product
    - Implement `calculate_nops_award_risk()` without vintage check
    - Handle min 4 NOPS (1,000 KSH)
    - Handle min 5 NOPS (1,500 KSH)
    - No ANP checks for Risk product
    - _Requirements: 21.1, 21.2, 21.3_

  - [ ]* 20.4 Write property test for NOPS award product type specificity
    - **Property 37: NOPS Award Product Type Specificity**
    - **Validates: Requirements 19.1, 20.1, 21.1**

- [ ] 21. Implement monthly ANP category awards
  - [ ] 21.1 Create ANP awards calculator for Conventional product
    - Implement `calculate_anp_award_conventional()` with vintage and growth checks
    - Handle vintage < 1 year, ANP 100k-199k (1,000 KSH)
    - Handle ANP 200k-299k with 20% growth (2,000 KSH)
    - Handle ANP 300k-399k with 20% growth (3,000 KSH)
    - Handle ANP 400k-599k with 20% growth (4,000 KSH)
    - Handle ANP 600k-999k with 20% growth (6,000 KSH)
    - Handle ANP ≥ 1M with 20% growth (8,000 KSH)
    - Handle frequency = annual/single (1% of ANP)
    - Implement leadership bonuses for Unit (min 2 NOPS, 300k ANP, 20% growth, +1,000), Branch (min 2 NOPS, 500k ANP, 20% growth, +2,000), National (min 2 NOPS, 1M ANP, 20% growth, +3,000)
    - _Requirements: 22.1, 22.2, 22.3, 22.4, 22.5, 22.6, 22.7, 22.8, 22.9, 22.10_

  - [ ] 21.2 Create ANP awards calculator for Faida product
    - Implement `calculate_anp_award_faida()` with vintage and growth checks
    - Handle vintage < 1 year, ANP 100k-199k (500 KSH)
    - Handle ANP 200k-299k with 20% growth (1,000 KSH)
    - Handle ANP 300k-399k with 20% growth (1,500 KSH)
    - Handle ANP 400k-599k with 20% growth (2,000 KSH)
    - Handle ANP 600k-999k with 20% growth (3,000 KSH)
    - Handle ANP ≥ 1M with 20% growth (4,000 KSH)
    - Implement leadership bonuses for Unit (min 2 NOPS, 300k ANP, 20% growth, +1,000), Branch (min 2 NOPS, 600k ANP, 20% growth, +2,000), National (min 2 NOPS, 1M ANP, 20% growth, +3,000)
    - _Requirements: 23.1, 23.2, 23.3, 23.4, 23.5, 23.6, 23.7, 23.8, 23.9, 23.10_

  - [ ] 21.3 Create ANP awards calculator for Faida SP product
    - Implement `calculate_anp_award_faida_sp()` with GWP handling
    - Handle ANP < 1M (1% of ANP)
    - Handle ANP ≥ 1M (1% of GWP)
    - Implement leadership bonuses for Unit (min 2 NOPS, 300k ANP, 20% growth, +1,000), Branch (min 2 NOPS, 600k ANP, 20% growth, +2,000), National (min 2 NOPS, 1M ANP, 20% growth, +3,000)
    - _Requirements: 24.1, 24.2, 24.3, 24.4, 24.5, 24.6_

  - [ ] 21.4 Create ANP awards calculator for Risk product
    - Implement `calculate_anp_award_risk()` with ANP tiers
    - Handle ANP 10k-29k (500 KSH)
    - Handle ANP 30k-59k (1,000 KSH)
    - Handle ANP 60k-99k (1,500 KSH)
    - Handle ANP ≥ 100k (2,000 KSH)
    - _Requirements: 25.1, 25.2, 25.3, 25.4_

  - [ ]* 21.5 Write property test for ANP award product type specificity
    - **Property 38: ANP Award Product Type Specificity**
    - **Validates: Requirements 22.1, 23.1, 24.1, 25.1**

- [ ] 22. Implement monthly growth and top achievers awards
  - [ ] 22.1 Create growth awards calculator
    - Implement `calculate_growth_award()` with ANP_Growth tiers
    - Handle 100%-199% growth (2,000 KSH)
    - Handle 200%-299% growth (3,000 KSH)
    - Handle 300%-399% growth (4,000 KSH)
    - Handle 400%-499% growth (5,000 KSH)
    - Handle ≥ 500% growth (6,000 KSH)
    - _Requirements: 26.1, 26.2, 26.3, 26.4, 26.5_

  - [ ] 22.2 Create Top Achievers Club awards calculator
    - Implement `calculate_top_achievers_award()` checking NOPS ≥ 5 OR ANP ≥ 300k
    - Award 1,000 KSH when eligible
    - Apply in addition to other category awards
    - _Requirements: 27.1, 27.2_

  - [ ]* 22.3 Write property test for growth award tier calculation
    - **Property 39: Growth Award Tier Calculation**
    - **Validates: Requirements 26.1, 26.2, 26.3, 26.4, 26.5**

  - [ ]* 22.4 Write property test for Top Achievers Club eligibility
    - **Property 40: Top Achievers Club Eligibility**
    - **Validates: Requirements 27.1, 27.2**

- [ ] 23. Implement customizable persistency validation
  - [ ] 23.1 Create PersistencyThresholds model in schemas
    - Define threshold_2025 and threshold_2026 fields with defaults (70, 80)
    - Add validation for values between 0-100
    - _Requirements: 28.1, 30.1, 30.3_

  - [ ] 23.2 Update IncentiveCalculator persistency validation
    - Implement `validate_persistency_custom()` accepting PersistencyThresholds
    - Check persist_2025 ≥ threshold_2025 AND persist_2026 ≥ threshold_2026
    - Return status and remarks ("OK" or "Qualified wst persistency")
    - Do not reduce award amounts based on persistency status
    - _Requirements: 28.1, 28.2, 28.3, 28.5, 28.6_

  - [ ] 23.3 Update API request models with persistency parameters
    - Add optional persistency_threshold_2025 and persistency_threshold_2026 to WeeklyAnalyticsRequest
    - Add optional persistency_threshold_2025 and persistency_threshold_2026 to MonthlyAnalyticsRequest
    - Add validation for threshold values (0-100)
    - _Requirements: 30.1, 30.2, 30.4_

  - [ ]* 23.4 Write property test for customizable persistency threshold application
    - **Property 41: Customizable Persistency Threshold Application**
    - **Validates: Requirements 28.1, 28.2, 28.3, 28.5, 28.6**

  - [ ]* 23.5 Write property test for persistency threshold customization
    - **Property 42: Persistency Threshold Customization**
    - **Validates: Requirements 30.1, 30.2, 30.3, 30.4**

- [ ] 24. Implement enhanced report generation
  - [ ] 24.1 Create EnhancedReportGenerator class
    - Implement `generate_weekly_awards_sheet()` with product type breakdown
    - Implement `generate_monthly_awards_sheet()` with award category breakdown
    - Implement `generate_product_type_breakdown_sheet()` with summary statistics
    - Implement `generate_leadership_board_sheet()` with unit/branch/national leaders
    - _Requirements: 29.1, 29.2, 29.3, 29.4, 29.5_

  - [ ] 24.2 Update AnalyticsService for weekly awards
    - Implement `process_weekly_awards()` orchestrating full pipeline
    - Parse Excel → Filter by date range → Aggregate metrics → Calculate weekly awards → Calculate leadership bonuses → Validate persistency → Generate report
    - _Requirements: 17.1, 17.2, 17.3, 17.4, 17.5, 18.1, 18.2, 18.3, 18.4, 18.5_

  - [ ] 24.3 Update AnalyticsService for monthly awards
    - Implement `process_monthly_awards()` orchestrating full pipeline
    - Parse Excel → Filter by date range → Aggregate metrics → Calculate NOPS awards → Calculate ANP awards → Calculate growth awards → Calculate leadership bonuses → Calculate Top Achievers awards → Validate persistency → Generate report
    - _Requirements: 19.1, 20.1, 21.1, 22.1, 22.2, 23.1, 27.1, 28.1_

  - [ ]* 24.4 Write property test for award category separation
    - **Property 43: Award Category Separation**
    - **Validates: Requirements 29.3, 29.4**

  - [ ]* 24.5 Write property test for product type breakdown completeness
    - **Property 44: Product Type Breakdown Completeness**
    - **Validates: Requirements 29.2, 29.5**

- [ ] 25. Update API endpoints for enhanced functionality
  - [ ] 25.1 Update POST /analyze/weekly endpoint
    - Accept persistency_threshold_2025 and persistency_threshold_2026 parameters
    - Call updated AnalyticsService.process_weekly_awards()
    - Return StreamingResponse with weekly awards Excel file
    - _Requirements: 11.1, 11.2, 11.3, 11.4, 30.1, 30.2_

  - [ ] 25.2 Update POST /analyze/monthly endpoint
    - Accept persistency_threshold_2025 and persistency_threshold_2026 parameters
    - Call updated AnalyticsService.process_monthly_awards()
    - Return StreamingResponse with monthly awards Excel file
    - _Requirements: 12.1, 12.2, 12.3, 12.4, 12.5, 30.1, 30.2_

- [ ] 26. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 27. Write integration tests for enhanced features
  - [ ]* 27.1 Create integration tests for weekly awards
    - Test POST /analyze/weekly with valid inputs
    - Test weekly award calculations for different ANP tiers
    - Test weekly leadership bonus accumulation
    - Test persistency threshold customization
    - Verify Excel file structure with product type breakdown
    - _Requirements: 17.1, 18.1, 28.1, 30.1_

  - [ ]* 27.2 Create integration tests for monthly awards
    - Test POST /analyze/monthly with valid inputs
    - Test NOPS category awards for each product type
    - Test ANP category awards for each product type
    - Test growth category awards
    - Test Top Achievers Club awards
    - Test award category accumulation
    - Test persistency threshold customization
    - Verify Excel file structure with award category breakdown
    - _Requirements: 19.1, 20.1, 21.1, 22.1, 22.2, 28.1, 29.1, 30.1_

- [ ] 28. Final checkpoint - Ensure all tests pass
  - Run full test suite with `pytest --cov=app`
  - Verify coverage meets 80%+ for business logic
  - Ensure all property tests pass with 100 iterations
  - Ask the user if questions arise.
