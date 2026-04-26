"""Analytics orchestration service implementing the full TUCHAPE KAZI 2026 pipeline."""

import logging
from datetime import date
from io import BytesIO
from typing import Optional, List, Dict

from fastapi import HTTPException, UploadFile

from app.schemas.models import AgentMetrics, AgentIncentive, SMIncentive, HOAMetrics
from app.services.aggregator import DataAggregator
from app.services.calculator import IncentiveCalculator
from app.utils.date_filter import DateFilter
from app.utils.parser import ExcelParser
from app.utils.report_generator import ReportGenerator

logger = logging.getLogger(__name__)


class AnalyticsService:
    """Orchestrate the analytics pipeline."""

    def __init__(self):
        self.parser = ExcelParser()
        self.date_filter = DateFilter()
        self.aggregator = DataAggregator()
        self.calculator = IncentiveCalculator()
        self.report_generator = ReportGenerator()

    # ------------------------------------------------------------------
    # WEEKLY AWARDS (enhanced)
    # ------------------------------------------------------------------

    def process_weekly_awards(
        self,
        file: UploadFile,
        start_date: date,
        end_date: date,
        persistency_threshold_2025: float = 70.0,
        persistency_threshold_2026: float = 80.0,
    ) -> BytesIO:
        """
        Full weekly awards pipeline.

        Pipeline:
        1. Parse Excel (with new columns)
        2. Filter by date range
        3. Aggregate agent metrics
        4. Calculate weekly ANP-tier award (no vintage check)
        5. Identify weekly leaders (unit / branch / national)
        6. Validate persistency with custom thresholds
        7. Calculate Top Achievers Club
        8. Generate multi-sheet Excel report
        """
        try:
            logger.info(f"Processing weekly awards: {start_date} to {end_date}")

            df = self.parser.parse_excel(file)
            filtered_df = self.date_filter.filter_by_date_range(df, start_date, end_date)
            agent_metrics = self.aggregator.aggregate_agent_metrics(filtered_df)

            # Identify weekly leaders (uses NOP/ANP ranking)
            weekly_leaders = self.calculator.identify_weekly_leaders(
                agent_metrics,
                persistency_threshold_2025,
                persistency_threshold_2026,
            )

            rows = []
            for am in agent_metrics:
                weekly_award = self.calculator.calculate_weekly_award(am.anp)
                top_achievers = self.calculator.calculate_top_achievers_award(am.nop, am.anp)
                leadership_bonus = weekly_leaders.get(am.agent_code, {}).get("bonus", 0.0)
                total_award = weekly_award + leadership_bonus + top_achievers

                persist_status, persist_remark = self.calculator.validate_persistency_custom(
                    am, persistency_threshold_2025, persistency_threshold_2026
                )

                leader_roles = weekly_leaders.get(am.agent_code, {}).get("qualified_for", [])

                rows.append({
                    "Agent Code": am.agent_code,
                    "SM": am.sm,
                    "HOA": am.hoa,
                    "Product Type": am.product_type,
                    "Vintage (yrs)": am.vintage,
                    "NOP": am.nop,
                    "ANP (KES)": round(am.anp, 2),
                    "Weekly Award (KES)": round(weekly_award, 2),
                    "Leadership Bonus (KES)": round(leadership_bonus, 2),
                    "Top Achievers Award (KES)": round(top_achievers, 2),
                    "Total Award (KES)": round(total_award, 2),
                    "Persistency Status": persist_status,
                    "Remarks": persist_remark if persist_remark else (", ".join(leader_roles) if leader_roles else ""),
                    # internal key for sorting
                    "total_award": total_award,
                    "agent_code": am.agent_code,
                    "product_type": am.product_type,
                })

            # Also build legacy SM / HOA / leadership board for extra sheets
            sm_metrics = self.aggregator.aggregate_sm_metrics(agent_metrics)
            hoa_metrics = self.aggregator.aggregate_hoa_metrics(agent_metrics)
            sm_incentives = [self.calculator.calculate_sm_incentive(sm) for sm in sm_metrics]
            leadership_board = self._build_weekly_leadership_board(agent_metrics, weekly_leaders)

            # Generate report
            from openpyxl import Workbook
            wb = Workbook()
            if "Sheet" in wb.sheetnames:
                wb.remove(wb["Sheet"])

            self.report_generator.create_weekly_awards_sheet(wb, rows)
            self.report_generator.create_product_type_breakdown_sheet(wb, rows)
            self.report_generator.create_leadership_board_sheet(wb, leadership_board)
            self.report_generator.create_sm_summary_sheet(wb, sm_incentives)
            self.report_generator.create_hoa_summary_sheet(wb, hoa_metrics)
            self.report_generator.create_raw_aggregation_sheet(wb, filtered_df)

            buffer = BytesIO()
            wb.save(buffer)
            buffer.seek(0)
            logger.info("Weekly awards report generated successfully")
            return buffer

        except ValueError as e:
            logger.error(f"Validation error: {e}")
            raise HTTPException(status_code=400, detail=str(e))
        except TypeError as e:
            logger.error(f"Type error: {e}")
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            logger.error(f"Unexpected error: {e}", exc_info=True)
            raise HTTPException(status_code=500, detail="Internal server error")
        finally:
            try:
                file.file.close()
            except Exception:
                pass

    # ------------------------------------------------------------------
    # MONTHLY AWARDS (enhanced)
    # ------------------------------------------------------------------

    def process_monthly_awards(
        self,
        file: UploadFile,
        month: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        persistency_threshold_2025: float = 70.0,
        persistency_threshold_2026: float = 80.0,
    ) -> BytesIO:
        """
        Full monthly awards pipeline.

        Pipeline:
        1. Parse Excel (with new columns)
        2. Filter by month or date range
        3. Aggregate agent metrics
        4. Calculate NOPS category awards (per product type)
        5. Calculate ANP category awards (per product type)
        6. Calculate Growth category awards
        7. Calculate monthly leadership bonuses (per product type)
        8. Calculate Top Achievers Club
        9. Validate persistency with custom thresholds
        10. Generate multi-sheet Excel report
        """
        try:
            logger.info(f"Processing monthly awards: month={month}, {start_date}–{end_date}")

            df = self.parser.parse_excel(file)
            if month:
                filtered_df = self.date_filter.filter_by_month(df, month)
            else:
                filtered_df = self.date_filter.filter_by_date_range(df, start_date, end_date)

            agent_metrics = self.aggregator.aggregate_agent_metrics(filtered_df)

            # Identify all monthly leaders per product type
            monthly_leaders = self._identify_monthly_leaders(agent_metrics)

            rows = []
            for am in agent_metrics:
                pt = am.product_type

                # --- NOPS award ---
                if pt == "Conventional":
                    nops_award = self.calculator.calculate_nops_award_conventional(am.nop, am.vintage)
                elif pt in ("Faida", "Faida SP"):
                    nops_award = self.calculator.calculate_nops_award_faida(am.nop, am.vintage)
                elif pt == "Risk":
                    nops_award = self.calculator.calculate_nops_award_risk(am.nop)
                else:
                    nops_award = 0.0

                # --- ANP award ---
                if pt == "Conventional":
                    anp_award = self.calculator.calculate_anp_award_conventional(
                        am.anp, am.anp_growth, am.vintage, am.frequency
                    )
                elif pt == "Faida":
                    anp_award = self.calculator.calculate_anp_award_faida(
                        am.anp, am.anp_growth, am.vintage
                    )
                elif pt == "Faida SP":
                    anp_award = self.calculator.calculate_anp_award_faida_sp(am.anp, am.gwp)
                elif pt == "Risk":
                    anp_award = self.calculator.calculate_anp_award_risk(am.anp)
                else:
                    anp_award = 0.0

                # --- Growth award ---
                growth_award = self.calculator.calculate_growth_award(am.anp_growth)

                # --- Leadership bonus ---
                leadership_bonus = monthly_leaders.get(am.agent_code, {}).get("bonus", 0.0)

                # --- Top Achievers ---
                top_achievers = self.calculator.calculate_top_achievers_award(am.nop, am.anp)

                total_award = nops_award + anp_award + growth_award + leadership_bonus + top_achievers

                persist_status, persist_remark = self.calculator.validate_persistency_custom(
                    am, persistency_threshold_2025, persistency_threshold_2026
                )

                leader_roles = monthly_leaders.get(am.agent_code, {}).get("qualified_for", [])

                rows.append({
                    "Agent Code": am.agent_code,
                    "SM": am.sm,
                    "HOA": am.hoa,
                    "Product Type": pt,
                    "Vintage (yrs)": am.vintage,
                    "NOP": am.nop,
                    "ANP (KES)": round(am.anp, 2),
                    "ANP Growth (%)": round(am.anp_growth, 2),
                    "NOPS Award (KES)": round(nops_award, 2),
                    "ANP Award (KES)": round(anp_award, 2),
                    "Growth Award (KES)": round(growth_award, 2),
                    "Leadership Bonus (KES)": round(leadership_bonus, 2),
                    "Top Achievers Award (KES)": round(top_achievers, 2),
                    "Total Award (KES)": round(total_award, 2),
                    "Persistency Status": persist_status,
                    "Remarks": persist_remark if persist_remark else (", ".join(leader_roles) if leader_roles else ""),
                    # internal keys
                    "total_award": total_award,
                    "agent_code": am.agent_code,
                    "product_type": pt,
                })

            # Legacy sheets
            sm_metrics = self.aggregator.aggregate_sm_metrics(agent_metrics)
            hoa_metrics = self.aggregator.aggregate_hoa_metrics(agent_metrics)
            sm_incentives = [self.calculator.calculate_sm_incentive(sm) for sm in sm_metrics]
            leadership_board = self._build_monthly_leadership_board(agent_metrics, monthly_leaders)

            # Generate report
            from openpyxl import Workbook
            wb = Workbook()
            if "Sheet" in wb.sheetnames:
                wb.remove(wb["Sheet"])

            self.report_generator.create_monthly_awards_sheet(wb, rows)
            self.report_generator.create_product_type_breakdown_sheet(wb, rows)
            self.report_generator.create_leadership_board_sheet(wb, leadership_board)
            self.report_generator.create_sm_summary_sheet(wb, sm_incentives)
            self.report_generator.create_hoa_summary_sheet(wb, hoa_metrics)
            self.report_generator.create_raw_aggregation_sheet(wb, filtered_df)

            buffer = BytesIO()
            wb.save(buffer)
            buffer.seek(0)
            logger.info("Monthly awards report generated successfully")
            return buffer

        except ValueError as e:
            logger.error(f"Validation error: {e}")
            raise HTTPException(status_code=400, detail=str(e))
        except TypeError as e:
            logger.error(f"Type error: {e}")
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            logger.error(f"Unexpected error: {e}", exc_info=True)
            raise HTTPException(status_code=500, detail="Internal server error")
        finally:
            try:
                file.file.close()
            except Exception:
                pass

    # ------------------------------------------------------------------
    # LEGACY endpoints (kept for backward compatibility)
    # ------------------------------------------------------------------

    def process_weekly_analytics(
        self,
        file: UploadFile,
        start_date: date,
        end_date: date,
        persistency_threshold_2025: float = 70.0,
        persistency_threshold_2026: float = 80.0,
    ) -> BytesIO:
        """Backward-compatible weekly analytics — delegates to process_weekly_awards."""
        return self.process_weekly_awards(
            file, start_date, end_date,
            persistency_threshold_2025, persistency_threshold_2026
        )

    def process_monthly_analytics(
        self,
        file: UploadFile,
        month: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        persistency_threshold_2025: float = 70.0,
        persistency_threshold_2026: float = 80.0,
    ) -> BytesIO:
        """Backward-compatible monthly analytics — delegates to process_monthly_awards."""
        return self.process_monthly_awards(
            file, month, start_date, end_date,
            persistency_threshold_2025, persistency_threshold_2026
        )

    # ------------------------------------------------------------------
    # HELPERS
    # ------------------------------------------------------------------

    def _identify_monthly_leaders(
        self, agent_metrics: List[AgentMetrics]
    ) -> Dict[str, Dict]:
        """
        Identify all monthly leaders across all product types and accumulate bonuses.
        Persistency is NOT checked here — it is reported as a remark only.
        """
        bonuses: Dict[str, Dict] = {}

        def _add(code: str, amount: float, role: str):
            if code not in bonuses:
                bonuses[code] = {"bonus": 0.0, "qualified_for": []}
            bonuses[code]["bonus"] += amount
            bonuses[code]["qualified_for"].append(role)

        unique_sms = set(a.sm for a in agent_metrics)
        unique_hoas = set(a.hoa for a in agent_metrics)

        # --- Conventional NOPS leaders ---
        for sm in unique_sms:
            code = self.calculator.identify_nops_unit_leader_conventional(agent_metrics, sm)
            if code:
                _add(code, 1000, "NOPS Unit Leader (Conventional)")
        for hoa in unique_hoas:
            code = self.calculator.identify_nops_branch_leader_conventional(agent_metrics, hoa)
            if code:
                _add(code, 2000, "NOPS Branch Leader (Conventional)")
        code = self.calculator.identify_nops_national_leader_conventional(agent_metrics)
        if code:
            _add(code, 3000, "NOPS National Leader (Conventional)")

        # --- Faida/Faida SP NOPS leaders ---
        for sm in unique_sms:
            code = self.calculator.identify_nops_unit_leader_faida(agent_metrics, sm)
            if code:
                _add(code, 1000, "NOPS Unit Leader (Faida)")
        for hoa in unique_hoas:
            code = self.calculator.identify_nops_branch_leader_faida(agent_metrics, hoa)
            if code:
                _add(code, 2000, "NOPS Branch Leader (Faida)")
        code = self.calculator.identify_nops_national_leader_faida(agent_metrics)
        if code:
            _add(code, 3000, "NOPS National Leader (Faida)")

        # --- Conventional ANP leaders ---
        for sm in unique_sms:
            code = self.calculator.identify_anp_unit_leader_conventional(agent_metrics, sm)
            if code:
                _add(code, 1000, "ANP Unit Leader (Conventional)")
        for hoa in unique_hoas:
            code = self.calculator.identify_anp_branch_leader_conventional(agent_metrics, hoa)
            if code:
                _add(code, 2000, "ANP Branch Leader (Conventional)")
        code = self.calculator.identify_anp_national_leader_conventional(agent_metrics)
        if code:
            _add(code, 3000, "ANP National Leader (Conventional)")

        # --- Faida ANP leaders ---
        for sm in unique_sms:
            code = self.calculator.identify_anp_unit_leader_faida(agent_metrics, sm)
            if code:
                _add(code, 1000, "ANP Unit Leader (Faida)")
        for hoa in unique_hoas:
            code = self.calculator.identify_anp_branch_leader_faida(agent_metrics, hoa)
            if code:
                _add(code, 2000, "ANP Branch Leader (Faida)")
        code = self.calculator.identify_anp_national_leader_faida(agent_metrics)
        if code:
            _add(code, 3000, "ANP National Leader (Faida)")

        # --- Faida SP ANP leaders ---
        for sm in unique_sms:
            code = self.calculator.identify_anp_unit_leader_faida_sp(agent_metrics, sm)
            if code:
                _add(code, 1000, "ANP Unit Leader (Faida SP)")
        for hoa in unique_hoas:
            code = self.calculator.identify_anp_branch_leader_faida_sp(agent_metrics, hoa)
            if code:
                _add(code, 2000, "ANP Branch Leader (Faida SP)")
        code = self.calculator.identify_anp_national_leader_faida_sp(agent_metrics)
        if code:
            _add(code, 3000, "ANP National Leader (Faida SP)")

        return bonuses

    def _build_weekly_leadership_board(
        self, agent_metrics: List[AgentMetrics], weekly_leaders: Dict
    ) -> Dict:
        unique_sms = set(a.sm for a in agent_metrics)
        unique_hoas = set(a.hoa for a in agent_metrics)

        unit_leaders = []
        for sm in unique_sms:
            code = self.calculator.identify_weekly_unit_leader(agent_metrics, sm)
            if code:
                bonus = weekly_leaders.get(code, {}).get("bonus", 0)
                unit_leaders.append((code, sm, 1000 if bonus > 0 else 0))

        branch_leaders = []
        for hoa in unique_hoas:
            code = self.calculator.identify_weekly_branch_leader(agent_metrics, hoa)
            if code:
                bonus = weekly_leaders.get(code, {}).get("bonus", 0)
                branch_leaders.append((code, hoa, 2000 if bonus > 0 else 0))

        national_leader = None
        code = self.calculator.identify_weekly_national_leader(agent_metrics)
        if code:
            national_leader = (code, 3000)

        return {
            "unit_leaders": unit_leaders,
            "branch_leaders": branch_leaders,
            "national_leader": national_leader,
        }

    def _build_monthly_leadership_board(
        self, agent_metrics: List[AgentMetrics], monthly_leaders: Dict
    ) -> Dict:
        """Build a simplified leadership board from monthly leader data."""
        unit_entries = []
        branch_entries = []
        national_entry = None

        for code, info in monthly_leaders.items():
            roles = info.get("qualified_for", [])
            bonus = info.get("bonus", 0)
            agent = next((a for a in agent_metrics if a.agent_code == code), None)
            if not agent:
                continue
            for role in roles:
                if "Unit" in role:
                    unit_entries.append((code, agent.sm, bonus))
                    break
            for role in roles:
                if "Branch" in role:
                    branch_entries.append((code, agent.hoa, bonus))
                    break
            for role in roles:
                if "National" in role and national_entry is None:
                    national_entry = (code, bonus)
                    break

        return {
            "unit_leaders": unit_entries,
            "branch_leaders": branch_entries,
            "national_leader": national_entry,
        }

    def _build_leadership_board(self, agent_metrics, leadership_info):
        """Legacy helper kept for backward compatibility."""
        return self._build_weekly_leadership_board(agent_metrics, leadership_info)
