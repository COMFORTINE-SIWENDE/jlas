# Requirements Document

## Introduction

The Insurance Incentive Analytics Engine is a FastAPI-based system that processes uploaded Excel files containing insurance policy data and computes weekly and monthly incentive analytics based on the TUCHAPE KAZI 2026 incentive rules. The system aggregates policy data at agent, sales manager (SM), and head of agency (HOA) levels, applies tier-based incentive calculations, identifies leading agents, and generates multi-sheet Excel reports.

## Glossary

- **System**: The Insurance Incentive Analytics Engine
- **Policy**: A single insurance policy record identified by V_POLICY_NO
- **NOP**: Number of Policies (count of unique V_POLICY_NO)
- **ANP**: Annual Premium (sum of TOTAL_ANNUAL_PREM)
- **Agent**: An insurance agent identified by Agent Code
- **SM**: Sales Manager identified by sm code
- **HOA**: Head of Agency identified by hoa code
- **Persistency**: Retention rate expressed as percentage (2025 persist, 2026 persist)
- **Base_Incentive**: Weekly incentive calculated per agent based on NOP and ANP thresholds
- **Leadership_Bonus**: Additional incentive for top-performing agents (Unit Leader, Branch Leader, National Leader)
- **Unit**: Group of agents under a single SM
- **Branch**: Group of SMs under a single HOA
- **Tier**: SM incentive classification level (A through F)
- **Input_Excel**: Uploaded Excel file containing policy data
- **Output_Excel**: Generated multi-sheet Excel report with analytics
- **Date_Range**: User-specified start_date and end_date for filtering records
- **Parser**: Component that reads and validates Input_Excel structure
- **Aggregator**: Component that groups and sums policy data
- **Incentive_Calculator**: Component that applies TUCHAPE KAZI 2026 rules
- **Report_Generator**: Component that creates Output_Excel with multiple sheets
- **Pretty_Printer**: Component that formats data structures into Excel format

## Requirements

### Requirement 1: Upload and Parse Excel Files

**User Story:** As a user, I want to upload Excel files containing insurance policy data, so that the system can process and analyze the data.

#### Acceptance Criteria

1. WHEN a user uploads an Excel file via POST /upload, THE System SHALL store the file temporarily in memory or filesystem
2. THE Parser SHALL validate that the Input_Excel contains required columns: Date, V_POLICY_NO, TOTAL_ANNUAL_PREM, Agent Code, sm, hoa, 2025 persist, 2026 persist
3. WHEN the Input_Excel is missing required columns, THE System SHALL return an error message listing the missing columns
4. THE Parser SHALL convert the Date column to datetime format
5. THE Parser SHALL convert TOTAL_ANNUAL_PREM to float type
6. THE Parser SHALL remove percentage symbols from persistency columns and convert to float
7. WHEN conversion fails for any field, THE System SHALL return an error message identifying the problematic row and column
8. THE Pretty_Printer SHALL format analytics results into multi-sheet Excel format
9. FOR ALL valid analytics results, THE System SHALL generate Output_Excel that can be parsed back into equivalent data structures (round-trip property)

### Requirement 2: Filter Data by Date Range

**User Story:** As a user, I want to filter policy data by date range, so that I can analyze weekly or monthly performance.

#### Acceptance Criteria

1. WHEN a user provides start_date and end_date via POST /analyze/weekly, THE System SHALL filter records where Date falls within the inclusive range [start_date, end_date]
2. WHEN a user provides month via POST /analyze/monthly, THE System SHALL filter records where Date falls within that calendar month
3. WHEN a user provides start_date and end_date via POST /analyze/monthly, THE System SHALL filter records within the specified range
4. WHEN the filtered dataset is empty, THE System SHALL return an error message indicating no records found for the specified date range
5. WHEN start_date is after end_date, THE System SHALL return an error message indicating invalid date range

### Requirement 3: Aggregate Agent-Level Metrics

**User Story:** As a user, I want to see agent-level NOP and ANP aggregations, so that I can understand individual agent performance.

#### Acceptance Criteria

1. THE Aggregator SHALL group filtered records by Agent Code
2. FOR EACH Agent Code, THE Aggregator SHALL compute NOP as the count of unique V_POLICY_NO values
3. FOR EACH Agent Code, THE Aggregator SHALL compute ANP as the sum of TOTAL_ANNUAL_PREM values
4. THE Aggregator SHALL include agents who also have SM or HOA roles in agent-level calculations
5. THE Aggregator SHALL preserve the association between Agent Code and their sm and hoa values

### Requirement 4: Calculate Agent Weekly Base Incentives

**User Story:** As a user, I want agent weekly incentives calculated according to TUCHAPE KAZI 2026 Table 1 rules, so that payouts are accurate and consistent.

#### Acceptance Criteria

1. WHEN an agent has NOP ≥ 1 AND ANP < 60,000, THE Incentive_Calculator SHALL compute Base_Incentive as 500 × NOP with a maximum cap of 5,000
2. WHEN an agent has NOP ≥ 1 AND 60,000 ≤ ANP ≤ 119,999, THE Incentive_Calculator SHALL compute Base_Incentive as 750 × NOP with a maximum cap of 7,500
3. WHEN an agent has NOP ≥ 1 AND ANP ≥ 120,000, THE Incentive_Calculator SHALL compute Base_Incentive as 1,000 × NOP with a maximum cap of 10,000
4. WHEN an agent has NOP = 0, THE Incentive_Calculator SHALL set Base_Incentive to 0
5. THE Incentive_Calculator SHALL apply exactly one incentive case per agent based on their NOP and ANP values

### Requirement 5: Validate Agent Persistency

**User Story:** As a user, I want agents with low persistency to be flagged, so that I can follow up on retention issues.

#### Acceptance Criteria

1. FOR EACH agent, THE System SHALL check if 2025 persist ≥ 85 AND 2026 persist ≥ 90
2. WHEN persistency conditions are NOT satisfied, THE System SHALL add the remark "Qualified but check on your persistency" to the agent record
3. WHEN persistency conditions are NOT satisfied, THE System SHALL retain the calculated Base_Incentive without reduction
4. WHEN persistency conditions are satisfied, THE System SHALL leave the remark field empty or set to "OK"

### Requirement 6: Identify and Reward Leading Agents

**User Story:** As a user, I want top-performing agents to receive leadership bonuses, so that high achievers are recognized and incentivized.

#### Acceptance Criteria

1. THE System SHALL rank agents by highest NOP, then by highest ANP in case of tie
2. FOR EACH Unit (group by sm), THE System SHALL identify the top-ranked agent who meets NOP ≥ 2 AND ANP ≥ 120,000 and award Leadership_Bonus of 1,000
3. FOR EACH Branch (group by hoa), THE System SHALL identify the top-ranked agent who meets NOP ≥ 2 AND ANP ≥ 240,000 and award Leadership_Bonus of 2,000
4. THE System SHALL identify the top-ranked agent nationally who meets NOP ≥ 2 AND ANP ≥ 360,000 and award Leadership_Bonus of 3,000
5. WHEN an agent qualifies for multiple leadership levels, THE System SHALL award all applicable bonuses cumulatively
6. WHEN no agent in a Unit, Branch, or National scope meets the eligibility criteria, THE System SHALL award no leadership bonus for that scope

### Requirement 7: Aggregate Sales Manager Metrics

**User Story:** As a user, I want to see SM-level NOP and ANP aggregations, so that I can evaluate sales manager performance.

#### Acceptance Criteria

1. THE Aggregator SHALL group filtered records by sm code
2. FOR EACH sm code, THE Aggregator SHALL compute Total NOP as the sum of NOP values for all agents under that SM
3. FOR EACH sm code, THE Aggregator SHALL compute Total ANP as the sum of ANP values for all agents under that SM

### Requirement 8: Calculate Sales Manager Weekly Incentives

**User Story:** As a user, I want SM weekly incentives calculated according to TUCHAPE KAZI 2026 Table 2 rules, so that manager payouts are accurate.

#### Acceptance Criteria

1. WHEN an SM has Total NOP ≥ 9 AND Total ANP ≥ 800,000, THE Incentive_Calculator SHALL assign Tier A with incentive 6,000
2. WHEN an SM has Total NOP ≥ 7 AND Total ANP ≥ 600,000, THE Incentive_Calculator SHALL assign Tier B with incentive 5,000
3. WHEN an SM has Total NOP ≥ 6 AND Total ANP ≥ 500,000, THE Incentive_Calculator SHALL assign Tier C with incentive 4,000
4. WHEN an SM has Total NOP ≥ 5 AND Total ANP ≥ 400,000, THE Incentive_Calculator SHALL assign Tier D with incentive 3,000
5. WHEN an SM has Total NOP ≥ 4 AND Total ANP ≥ 300,000, THE Incentive_Calculator SHALL assign Tier E with incentive 2,500
6. WHEN an SM has Total NOP ≥ 3 AND Total ANP ≥ 200,000, THE Incentive_Calculator SHALL assign Tier F with incentive 2,000
7. THE Incentive_Calculator SHALL assign the highest qualifying tier only for each SM
8. WHEN an SM does not meet any tier criteria, THE Incentive_Calculator SHALL assign no tier and set incentive to 0

### Requirement 9: Aggregate Head of Agency Metrics

**User Story:** As a user, I want to see HOA-level NOP and ANP aggregations, so that I can evaluate head of agency performance.

#### Acceptance Criteria

1. THE Aggregator SHALL group filtered records by hoa code
2. FOR EACH hoa code, THE Aggregator SHALL compute Total NOP as the sum of NOP values for all agents under SMs belonging to that HOA
3. FOR EACH hoa code, THE Aggregator SHALL compute Total ANP as the sum of ANP values for all agents under SMs belonging to that HOA

### Requirement 10: Generate Multi-Sheet Excel Reports

**User Story:** As a user, I want analytics results exported to a well-formatted multi-sheet Excel file, so that I can review and share the data easily.

#### Acceptance Criteria

1. THE Report_Generator SHALL create Sheet 1 named "Agent Weekly Summary" containing columns: Agent Code, SM, HOA, NOP, ANP, Base Incentive, Leadership Bonus, Total Incentive, Persistency Status, Remarks
2. THE Report_Generator SHALL create Sheet 2 named "Leadership Board" containing top agents for Unit Leader, Branch Leader, and National Leader categories
3. THE Report_Generator SHALL create Sheet 3 named "SM Summary" containing columns: SM Code, Total NOP, Total ANP, Tier, Incentive
4. THE Report_Generator SHALL create Sheet 4 named "HOA Summary" containing columns: HOA Code, Total NOP, Total ANP
5. THE Report_Generator SHALL create Sheet 5 named "Raw Aggregation" containing debug-level detail of all filtered and aggregated records
6. THE System SHALL return the Output_Excel as a downloadable file response
7. THE Report_Generator SHALL use clean, human-readable column names with proper capitalization and spacing

### Requirement 11: Provide Weekly Analytics API Endpoint

**User Story:** As a user, I want to request weekly analytics via API, so that I can integrate the system with other tools.

#### Acceptance Criteria

1. THE System SHALL expose POST /analyze/weekly endpoint
2. WHEN a user calls POST /analyze/weekly with start_date and end_date, THE System SHALL return a downloadable Output_Excel file containing weekly analytics
3. THE System SHALL validate that start_date and end_date are provided and in valid date format
4. WHEN validation fails, THE System SHALL return an HTTP 400 error with a descriptive message

### Requirement 12: Provide Monthly Analytics API Endpoint

**User Story:** As a user, I want to request monthly analytics via API, so that I can analyze performance over longer periods.

#### Acceptance Criteria

1. THE System SHALL expose POST /analyze/monthly endpoint
2. WHEN a user calls POST /analyze/monthly with month parameter, THE System SHALL return a downloadable Output_Excel file containing monthly analytics for that calendar month
3. WHEN a user calls POST /analyze/monthly with start_date and end_date parameters, THE System SHALL return a downloadable Output_Excel file containing analytics for that custom date range
4. THE System SHALL validate that either month OR (start_date AND end_date) are provided
5. WHEN validation fails, THE System SHALL return an HTTP 400 error with a descriptive message

### Requirement 13: Handle Edge Cases Gracefully

**User Story:** As a user, I want the system to handle invalid or edge-case data gracefully, so that I receive clear error messages instead of crashes.

#### Acceptance Criteria

1. WHEN the filtered dataset is empty after date range filtering, THE System SHALL return an HTTP 400 error with message "No records found for the specified date range"
2. WHEN TOTAL_ANNUAL_PREM values are missing or null, THE System SHALL treat them as 0 for ANP calculation
3. WHEN Date values are invalid or cannot be parsed, THE System SHALL return an HTTP 400 error identifying the problematic rows
4. WHEN duplicate V_POLICY_NO values exist within the same date range, THE System SHALL count each unique V_POLICY_NO only once per agent
5. WHEN Agent Code, sm, or hoa values are missing, THE System SHALL return an HTTP 400 error identifying the problematic rows

### Requirement 14: Maintain Stateless Operation

**User Story:** As a system administrator, I want the system to operate statelessly, so that it scales horizontally and requires no persistent storage.

#### Acceptance Criteria

1. THE System SHALL process each API request independently without relying on previous request state
2. THE System SHALL store uploaded files temporarily in memory or temporary filesystem locations
3. THE System SHALL clean up temporary files after generating the Output_Excel response
4. THE System SHALL NOT require a database for operation

### Requirement 15: Organize Code by Architectural Layers

**User Story:** As a developer, I want the codebase organized into clear architectural layers, so that business logic is separated from API and utility concerns.

#### Acceptance Criteria

1. THE System SHALL organize API endpoints in the routers/ directory
2. THE System SHALL organize business logic (aggregation, incentive calculation) in the services/ directory
3. THE System SHALL organize utility functions (file handling, validation) in the utils/ directory
4. THE System SHALL organize request and response data models in the schemas/ directory
5. THE System SHALL separate business rules, aggregation logic, and API layer into distinct modules
