"""Analytics orchestration service."""

import logging
from io import BytesIO
from datetime import date
from typing import Optional
from fastapi import UploadFile, HTTPException

from app.utils.parser import ExcelParser
from app.utils.date_filter import DateFilter
from app.utils.report_generator import ReportGenerator
from app.services.aggregator import DataAggregator
from app.services.calculator import IncentiveCalculator
from app.schemas.models import AgentIncentive

logger = logging.getLogger(__name__)


class AnalyticsService:
    """Orchestrate the analytics pipeline."""
    
    def __init__(self):
        self.parser = ExcelParser()
        self.date_filter = DateFilter()
        self.aggregator = DataAggregator()
        self.calculator = IncentiveCalculator()
        self.report_generator = ReportGenerator()
    
    def process_weekly_analytics(
        self,
        file: UploadFile,
        start_date: date,
        end_date: date
    ) -> BytesIO:
        """
        Process weekly analytics pipeline.
        
        Pipeline:
        1. Parse Excel file
        2. Filter by date range
        3. Aggregate metrics (agent, SM, HOA)
        4. Calculate incentives
        5. Identify leaders
        6. Generate Excel report
        
        Args:
            file: Uploaded Excel file
            start_date: Start of date range
            end_date: End of date range
            
        Returns:
            BytesIO buffer with Excel report
            
        Raises:
            HTTPException: For validation or processing errors
        """
        try:
            logger.info(f"Processing weekly analytics: {start_date} to {end_date}")
            
            # Step 1: Parse Excel
            df = self.parser.parse_excel(file)
            logger.info(f"Parsed {len(df)} records from Excel")
            
            # Step 2: Filter by date range
            filtered_df = self.date_filter.filter_by_date_range(df, start_date, end_date)
            logger.info(f"Filtered to {len(filtered_df)} records in date range")
            
            # Step 3: Aggregate metrics
            agent_metrics = self.aggregator.aggregate_agent_metrics(filtered_df)
            sm_metrics = self.aggregator.aggregate_sm_metrics(agent_metrics)
            hoa_metrics = self.aggregator.aggregate_hoa_metrics(agent_metrics)
            logger.info(f"Aggregated metrics: {len(agent_metrics)} agents, {len(sm_metrics)} SMs, {len(hoa_metrics)} HOAs")
            
            # Step 4: Calculate incentives
            agent_incentives = []
            for am in agent_metrics:
                base_incentive = self.calculator.calculate_agent_base_incentive(am)
                persistency_status, remarks = self.calculator.validate_persistency(am)
                
                if persistency_status != "OK":
                    logger.warning(f"Agent {am.agent_code} has low persistency: {am.persist_2025}%, {am.persist_2026}%")
                
                # Default remark for non-leaders
                default_remark = "Not Qualified" if persistency_status == "OK" else remarks
                
                agent_incentives.append(AgentIncentive(
                    agent_code=am.agent_code,
                    sm=am.sm,
                    hoa=am.hoa,
                    nop=am.nop,
                    anp=am.anp,
                    base_incentive=base_incentive,
                    leadership_bonus=0.0,  # Will be updated in next step
                    total_incentive=base_incentive,
                    persistency_status=persistency_status,
                    remarks=default_remark
                ))
            
            # Step 5: Identify leaders and add bonuses
            leadership_info = self.calculator.identify_leaders(agent_metrics)
            
            # Update agent incentives with leadership bonuses and remarks
            for ai in agent_incentives:
                if ai.agent_code in leadership_info:
                    info = leadership_info[ai.agent_code]
                    ai.leadership_bonus = info['bonus']
                    ai.total_incentive = ai.base_incentive + ai.leadership_bonus
                    
                    # Update remarks for leadership qualification
                    if info['qualified_for']:
                        leadership_text = ', '.join(info['qualified_for'])
                        if info['persistency_passed']:
                            ai.remarks = f"Qualified - {leadership_text} - Awarded extra cash"
                        else:
                            ai.remarks = f"Qualified but check on persistency - {leadership_text}"
            
            # Calculate SM incentives
            sm_incentives = [
                self.calculator.calculate_sm_incentive(sm)
                for sm in sm_metrics
            ]
            
            # Build leadership board
            leadership_board = self._build_leadership_board(agent_metrics, leadership_info)
            
            logger.info("Calculated all incentives and identified leaders")
            
            # Step 6: Generate Excel report
            report = self.report_generator.generate_excel_report(
                agent_incentives=agent_incentives,
                sm_incentives=sm_incentives,
                hoa_metrics=hoa_metrics,
                leadership_board=leadership_board,
                raw_data=filtered_df
            )
            
            logger.info("Generated Excel report successfully")
            return report
            
        except ValueError as e:
            logger.error(f"Validation error: {e}")
            raise HTTPException(status_code=400, detail=str(e))
        except TypeError as e:
            logger.error(f"Type conversion error: {e}")
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            logger.error(f"Unexpected error: {e}", exc_info=True)
            raise HTTPException(status_code=500, detail="Internal server error")
        finally:
            # Cleanup: Close file handle
            try:
                file.file.close()
            except:
                pass
    
    def process_monthly_analytics(
        self,
        file: UploadFile,
        month: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> BytesIO:
        """
        Process monthly analytics pipeline.
        
        Args:
            file: Uploaded Excel file
            month: Month in YYYY-MM format (optional)
            start_date: Start of custom date range (optional)
            end_date: End of custom date range (optional)
            
        Returns:
            BytesIO buffer with Excel report
            
        Raises:
            HTTPException: For validation or processing errors
        """
        try:
            logger.info(f"=== MONTHLY ANALYTICS CALLED === month={month}, start={start_date}, end={end_date}")
            print(f"=== MONTHLY ANALYTICS CALLED === month={month}, start={start_date}, end={end_date}")
            
            # Step 1: Parse Excel
            df = self.parser.parse_excel(file)
            logger.info(f"Parsed {len(df)} records from Excel")
            
            # Step 2: Filter by month or date range
            if month:
                filtered_df = self.date_filter.filter_by_month(df, month)
            else:
                filtered_df = self.date_filter.filter_by_date_range(df, start_date, end_date)
            
            logger.info(f"Filtered to {len(filtered_df)} records")
            
            # Step 3-6: Same as weekly analytics
            agent_metrics = self.aggregator.aggregate_agent_metrics(filtered_df)
            
            # MONTHLY REQUIREMENT: Filter agents with NOP >= 2
            logger.info(f"Before NOP filter: {len(agent_metrics)} agents")
            agents_before = len(agent_metrics)
            agents_with_nop_1 = [am for am in agent_metrics if am.nop == 1]
            logger.info(f"Agents with NOP=1 before filter: {len(agents_with_nop_1)}")
            for am in agents_with_nop_1[:5]:  # Log first 5
                logger.info(f"  Agent {am.agent_code}: NOP={am.nop}, ANP={am.anp}")
            
            agent_metrics = [am for am in agent_metrics if am.nop >= 2]
            print(f"=== FILTERED TO {len(agent_metrics)} AGENTS WITH NOP >= 2 ===")
            logger.info(f"After filtering NOP >= 2: {len(agent_metrics)} agents remain (removed {agents_before - len(agent_metrics)} agents)")
            
            # Filter raw data to only include agents that passed NOP >= 2 filter
            qualified_agent_codes = {am.agent_code for am in agent_metrics}
            filtered_df = filtered_df[filtered_df['Agent Code'].isin(qualified_agent_codes)]
            logger.info(f"Filtered raw data to {len(filtered_df)} records for qualified agents")
            
            sm_metrics = self.aggregator.aggregate_sm_metrics(agent_metrics)
            hoa_metrics = self.aggregator.aggregate_hoa_metrics(agent_metrics)
            
            agent_incentives = []
            for am in agent_metrics:
                base_incentive = self.calculator.calculate_agent_base_incentive(am)
                persistency_status, remarks = self.calculator.validate_persistency(am)
                
                if persistency_status != "OK":
                    logger.warning(f"Agent {am.agent_code} has low persistency")
                
                # Default remark for non-leaders
                default_remark = "Not Qualified" if persistency_status == "OK" else remarks
                
                agent_incentives.append(AgentIncentive(
                    agent_code=am.agent_code,
                    sm=am.sm,
                    hoa=am.hoa,
                    nop=am.nop,
                    anp=am.anp,
                    base_incentive=base_incentive,
                    leadership_bonus=0.0,
                    total_incentive=base_incentive,
                    persistency_status=persistency_status,
                    remarks=default_remark
                ))
            
            leadership_info = self.calculator.identify_leaders(agent_metrics)
            
            for ai in agent_incentives:
                if ai.agent_code in leadership_info:
                    info = leadership_info[ai.agent_code]
                    ai.leadership_bonus = info['bonus']
                    ai.total_incentive = ai.base_incentive + ai.leadership_bonus
                    
                    # Update remarks for leadership qualification
                    if info['qualified_for']:
                        leadership_text = ', '.join(info['qualified_for'])
                        if info['persistency_passed']:
                            ai.remarks = f"Qualified - {leadership_text} - Awarded extra cash"
                        else:
                            ai.remarks = f"Qualified but check on persistency - {leadership_text}"
            
            sm_incentives = [
                self.calculator.calculate_sm_incentive(sm)
                for sm in sm_metrics
            ]
            
            leadership_board = self._build_leadership_board(agent_metrics, leadership_info)
            
            report = self.report_generator.generate_excel_report(
                agent_incentives=agent_incentives,
                sm_incentives=sm_incentives,
                hoa_metrics=hoa_metrics,
                leadership_board=leadership_board,
                raw_data=filtered_df
            )
            
            logger.info("Generated Excel report successfully")
            return report
            
        except ValueError as e:
            logger.error(f"Validation error: {e}")
            raise HTTPException(status_code=400, detail=str(e))
        except TypeError as e:
            logger.error(f"Type conversion error: {e}")
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            logger.error(f"Unexpected error: {e}", exc_info=True)
            raise HTTPException(status_code=500, detail="Internal server error")
        finally:
            # Cleanup: Close file handle
            try:
                file.file.close()
            except:
                pass
    
    def _build_leadership_board(self, agent_metrics, leadership_info):
        """Build leadership board structure."""
        # Get unique SMs and HOAs
        unique_sms = set(a.sm for a in agent_metrics)
        unique_hoas = set(a.hoa for a in agent_metrics)
        
        # Unit leaders
        unit_leaders = []
        for sm in unique_sms:
            leader_code = self.calculator.identify_unit_leader(agent_metrics, sm)
            if leader_code and leader_code in leadership_info:
                info = leadership_info[leader_code]
                # Check if any qualified_for item contains "Unit Leader"
                has_unit_leader = any('Unit Leader' in q for q in info['qualified_for'])
                bonus = 1000 if (has_unit_leader and info['persistency_passed']) else 0
                unit_leaders.append((leader_code, sm, bonus))
        
        # Branch leaders
        branch_leaders = []
        for hoa in unique_hoas:
            leader_code = self.calculator.identify_branch_leader(agent_metrics, hoa)
            if leader_code and leader_code in leadership_info:
                info = leadership_info[leader_code]
                # Check if any qualified_for item contains "Branch Leader"
                has_branch_leader = any('Branch Leader' in q for q in info['qualified_for'])
                bonus = 2000 if (has_branch_leader and info['persistency_passed']) else 0
                branch_leaders.append((leader_code, hoa, bonus))
        
        # National leader
        national_leader = None
        leader_code = self.calculator.identify_national_leader(agent_metrics)
        if leader_code and leader_code in leadership_info:
            info = leadership_info[leader_code]
            # Check if any qualified_for item contains "National Leader"
            has_national_leader = any('National Leader' in q for q in info['qualified_for'])
            bonus = 3000 if (has_national_leader and info['persistency_passed']) else 0
            national_leader = (leader_code, bonus)
        
        return {
            'unit_leaders': unit_leaders,
            'branch_leaders': branch_leaders,
            'national_leader': national_leader
        }
