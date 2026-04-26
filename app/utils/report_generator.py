"""Excel report generator for analytics results."""

from io import BytesIO
from typing import List, Dict
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils.dataframe import dataframe_to_rows

from app.schemas.models import AgentIncentive, SMIncentive, HOAMetrics


class ReportGenerator:
    """Generate multi-sheet Excel reports for analytics results."""
    
    def generate_excel_report(
        self,
        agent_incentives: List[AgentIncentive],
        sm_incentives: List[SMIncentive],
        hoa_metrics: List[HOAMetrics],
        leadership_board: Dict[str, List[tuple]],
        raw_data: pd.DataFrame
    ) -> BytesIO:
        """
        Generate multi-sheet Excel workbook.
        
        Args:
            agent_incentives: List of agent incentive results
            sm_incentives: List of SM incentive results
            hoa_metrics: List of HOA metrics
            leadership_board: Dict with unit_leaders, branch_leaders, national_leader
            raw_data: Raw filtered DataFrame for debug sheet
            
        Returns:
            BytesIO buffer containing Excel file
        """
        wb = Workbook()
        
        # Remove default sheet
        if 'Sheet' in wb.sheetnames:
            wb.remove(wb['Sheet'])
        
        # Create sheets
        self.create_agent_summary_sheet(wb, agent_incentives)
        self.create_leadership_board_sheet(wb, leadership_board)
        self.create_sm_summary_sheet(wb, sm_incentives)
        self.create_hoa_summary_sheet(wb, hoa_metrics)
        self.create_raw_aggregation_sheet(wb, raw_data)
        
        # Save to BytesIO
        buffer = BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        
        return buffer
    
    def create_agent_summary_sheet(
        self, 
        wb: Workbook, 
        data: List[AgentIncentive]
    ):
        """Create Sheet 1: Agent Weekly Summary."""
        ws = wb.create_sheet("Agent Weekly Summary")
        
        # Convert to DataFrame
        df = pd.DataFrame([
            {
                'Agent Code': ai.agent_code,
                'SM': ai.sm,
                'HOA': ai.hoa,
                'NOP': ai.nop,
                'ANP (KES)': ai.anp,
                'Base Incentive (KES)': ai.base_incentive,
                'Leadership Bonus (KES)': ai.leadership_bonus,
                'Total Incentive (KES)': ai.total_incentive,
                'Remarks': ai.remarks
            }
            for ai in data
        ])
        
        # Sort by Total Incentive descending
        df = df.sort_values('Total Incentive (KES)', ascending=False)
        
        # Write to sheet
        for r_idx, row in enumerate(dataframe_to_rows(df, index=False, header=True), 1):
            for c_idx, value in enumerate(row, 1):
                cell = ws.cell(row=r_idx, column=c_idx, value=value)
                
                # Format header row
                if r_idx == 1:
                    cell.font = Font(bold=True, size=11)
                    cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
                else:
                    cell.font = Font(size=10)
        
        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
    
    def create_leadership_board_sheet(
        self, 
        wb: Workbook, 
        data: Dict[str, List[tuple]]
    ):
        """Create Sheet 2: Leadership Board."""
        ws = wb.create_sheet("Leadership Board")
        
        row = 1
        
        # Unit Leaders section
        ws.cell(row=row, column=1, value="Unit Leaders").font = Font(bold=True, size=12)
        row += 1
        
        headers = ['Agent Code', 'SM', 'Bonus Amount (KES)']
        for c_idx, header in enumerate(headers, 1):
            cell = ws.cell(row=row, column=c_idx, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
        row += 1
        
        for agent_code, sm, bonus in data.get('unit_leaders', []):
            ws.cell(row=row, column=1, value=agent_code)
            ws.cell(row=row, column=2, value=sm)
            ws.cell(row=row, column=3, value=bonus)
            row += 1
        
        row += 1
        
        # Branch Leaders section
        ws.cell(row=row, column=1, value="Branch Leaders").font = Font(bold=True, size=12)
        row += 1
        
        headers = ['Agent Code', 'HOA', 'Bonus Amount (KES)']
        for c_idx, header in enumerate(headers, 1):
            cell = ws.cell(row=row, column=c_idx, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
        row += 1
        
        for agent_code, hoa, bonus in data.get('branch_leaders', []):
            ws.cell(row=row, column=1, value=agent_code)
            ws.cell(row=row, column=2, value=hoa)
            ws.cell(row=row, column=3, value=bonus)
            row += 1
        
        row += 1
        
        # National Leader section
        ws.cell(row=row, column=1, value="National Leader").font = Font(bold=True, size=12)
        row += 1
        
        headers = ['Agent Code', 'Bonus Amount (KES)']
        for c_idx, header in enumerate(headers, 1):
            cell = ws.cell(row=row, column=c_idx, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
        row += 1
        
        if data.get('national_leader'):
            agent_code, bonus = data['national_leader']
            ws.cell(row=row, column=1, value=agent_code)
            ws.cell(row=row, column=2, value=bonus)
        
        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
    
    def create_sm_summary_sheet(
        self, 
        wb: Workbook, 
        data: List[SMIncentive]
    ):
        """Create Sheet 3: SM Summary."""
        ws = wb.create_sheet("SM Summary")
        
        # Convert to DataFrame
        df = pd.DataFrame([
            {
                'SM Code': si.sm_code,
                'Total NOP': si.total_nop,
                'Total ANP (KES)': si.total_anp,
                'Tier': si.tier if si.tier else 'None',
                'Incentive (KES)': si.incentive
            }
            for si in data
        ])
        
        # Sort by Incentive descending
        df = df.sort_values('Incentive (KES)', ascending=False)
        
        # Write to sheet
        for r_idx, row in enumerate(dataframe_to_rows(df, index=False, header=True), 1):
            for c_idx, value in enumerate(row, 1):
                cell = ws.cell(row=r_idx, column=c_idx, value=value)
                
                # Format header row
                if r_idx == 1:
                    cell.font = Font(bold=True, size=11)
                    cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
                else:
                    cell.font = Font(size=10)
        
        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
    
    def create_hoa_summary_sheet(
        self, 
        wb: Workbook, 
        data: List[HOAMetrics]
    ):
        """Create Sheet 4: HOA Summary."""
        ws = wb.create_sheet("HOA Summary")
        
        # Convert to DataFrame
        df = pd.DataFrame([
            {
                'HOA Code': hm.hoa_code,
                'Total NOP': hm.total_nop,
                'Total ANP (KES)': hm.total_anp
            }
            for hm in data
        ])
        
        # Sort by Total ANP descending
        df = df.sort_values('Total ANP (KES)', ascending=False)
        
        # Write to sheet
        for r_idx, row in enumerate(dataframe_to_rows(df, index=False, header=True), 1):
            for c_idx, value in enumerate(row, 1):
                cell = ws.cell(row=r_idx, column=c_idx, value=value)
                
                # Format header row
                if r_idx == 1:
                    cell.font = Font(bold=True, size=11)
                    cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
                else:
                    cell.font = Font(size=10)
        
        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
    
    def create_raw_aggregation_sheet(
        self, 
        wb: Workbook, 
        data: pd.DataFrame
    ):
        """Create Sheet 5: Raw Aggregation (debug view)."""
        ws = wb.create_sheet("Raw Aggregation")
        
        # Write to sheet
        for r_idx, row in enumerate(dataframe_to_rows(data, index=False, header=True), 1):
            for c_idx, value in enumerate(row, 1):
                cell = ws.cell(row=r_idx, column=c_idx, value=value)
                
                # Format header row
                if r_idx == 1:
                    cell.font = Font(bold=True, size=11)
                    cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
                else:
                    cell.font = Font(size=10)
        
        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width

    def create_weekly_awards_sheet(self, wb: Workbook, data: List[dict]):
        """Create Weekly Awards sheet with product type breakdown."""
        ws = wb.create_sheet("Weekly Awards", 0)
        _INTERNAL = {"total_award", "agent_code", "product_type"}
        self._write_dict_rows(ws, data, exclude_keys=_INTERNAL, header_color="4472C4")

    def create_monthly_awards_sheet(self, wb: Workbook, data: List[dict]):
        """Create Monthly Awards sheet with award category breakdown."""
        ws = wb.create_sheet("Monthly Awards", 1)
        _INTERNAL = {"total_award", "agent_code", "product_type"}
        self._write_dict_rows(ws, data, exclude_keys=_INTERNAL, header_color="70AD47")

    def create_product_type_breakdown_sheet(self, wb: Workbook, data: List[dict]):
        """Create Product Type Breakdown sheet with summary statistics."""
        ws = wb.create_sheet("Product Breakdown")
        df = pd.DataFrame(data)
        if "product_type" in df.columns and "total_award" in df.columns:
            summary = (
                df.groupby("product_type")
                .agg(
                    Agent_Count=("agent_code", "count"),
                    Total_Awards=("total_award", "sum"),
                    Avg_Award=("total_award", "mean"),
                    Max_Award=("total_award", "max"),
                )
                .round(2)
                .reset_index()
            )
            summary.columns = ["Product Type", "Agent Count", "Total Awards (KES)", "Avg Award (KES)", "Max Award (KES)"]
            self._write_dataframe(ws, summary, header_color="FFC000")

    def _write_dict_rows(
        self,
        ws,
        data: List[dict],
        exclude_keys: set = None,
        header_color: str = "CCCCCC",
    ):
        """Write a list of dicts to a worksheet, skipping internal keys."""
        if not data:
            return
        exclude_keys = exclude_keys or set()
        # Determine ordered headers (preserve insertion order, skip internals)
        headers = [k for k in data[0].keys() if k not in exclude_keys]
        # Sort by total_award descending if present
        rows = sorted(data, key=lambda r: r.get("total_award", 0), reverse=True)

        for c_idx, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=c_idx, value=header)
            cell.font = Font(bold=True, size=11, color="FFFFFF")
            cell.fill = PatternFill(start_color=header_color, end_color=header_color, fill_type="solid")

        for r_idx, row in enumerate(rows, 2):
            for c_idx, key in enumerate(headers, 1):
                ws.cell(row=r_idx, column=c_idx, value=row.get(key))

        self._auto_width(ws)

    def _write_dataframe(self, ws, df: pd.DataFrame, header_color: str = "CCCCCC"):
        """Write a DataFrame to a worksheet."""
        for c_idx, col in enumerate(df.columns, 1):
            cell = ws.cell(row=1, column=c_idx, value=col)
            cell.font = Font(bold=True, size=11, color="FFFFFF")
            cell.fill = PatternFill(start_color=header_color, end_color=header_color, fill_type="solid")
        for r_idx, row in enumerate(dataframe_to_rows(df, index=False, header=False), 2):
            for c_idx, value in enumerate(row, 1):
                ws.cell(row=r_idx, column=c_idx, value=value)
        self._auto_width(ws)

    def _auto_width(self, ws):
        for column in ws.columns:
            max_length = max((len(str(cell.value or "")) for cell in column), default=0)
            ws.column_dimensions[column[0].column_letter].width = min(max_length + 2, 50)
