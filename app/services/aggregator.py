"""Data aggregation service for agent, SM, and HOA metrics."""

import pandas as pd
from typing import List
from app.schemas.models import AgentMetrics, SMMetrics, HOAMetrics


class DataAggregator:
    """Aggregate policy data at agent, SM, and HOA levels."""
    
    def aggregate_agent_metrics(self, df: pd.DataFrame) -> List[AgentMetrics]:
        """
        Aggregate metrics by Agent Code.
        
        Args:
            df: DataFrame with policy records
            
        Returns:
            List of AgentMetrics with NOP and ANP computed
        """
        # Determine which columns are available (new columns may not exist in older files)
        agg_dict = {
            'V_POLICY_NO': 'nunique',
            'TOTAL_ANNUAL_PREM': 'sum',
            'sm': 'first',
            'hoa': 'first',
            '2025 persist': 'first',
            '2026 persist': 'first',
        }
        new_cols = ['vintage', 'product_type', 'ANP_growth', 'GWP', 'frequency']
        for col in new_cols:
            if col in df.columns:
                agg_dict[col] = 'first'

        # Group by Agent Code
        grouped = df.groupby('Agent Code').agg(agg_dict).reset_index()

        # Build rename map
        rename_map = {
            'Agent Code': 'agent_code',
            'V_POLICY_NO': 'nop',
            'TOTAL_ANNUAL_PREM': 'anp',
            'sm': 'sm',
            'hoa': 'hoa',
            '2025 persist': 'persist_2025',
            '2026 persist': 'persist_2026',
        }
        for col in new_cols:
            if col in grouped.columns:
                rename_map[col] = col.lower() if col != 'ANP_growth' else 'anp_growth'
        grouped = grouped.rename(columns=rename_map)

        # Convert to AgentMetrics objects
        agent_metrics = []
        for _, row in grouped.iterrows():
            agent_metrics.append(AgentMetrics(
                agent_code=row['agent_code'],
                sm=row['sm'],
                hoa=row['hoa'],
                nop=int(row['nop']),
                anp=float(row['anp']),
                persist_2025=float(row['persist_2025']),
                persist_2026=float(row['persist_2026']),
                vintage=float(row['vintage']) if 'vintage' in row else 0.0,
                product_type=str(row['product_type']) if 'product_type' in row else 'Conventional',
                anp_growth=float(row['anp_growth']) if 'anp_growth' in row else 0.0,
                gwp=float(row['gwp']) if 'gwp' in row else 0.0,
                frequency=str(row['frequency']) if 'frequency' in row else 'regular',
            ))
        
        return agent_metrics
    
    def aggregate_sm_metrics(
        self, 
        agent_metrics: List[AgentMetrics]
    ) -> List[SMMetrics]:
        """
        Aggregate metrics by SM code.
        
        Args:
            agent_metrics: List of agent-level metrics
            
        Returns:
            List of SMMetrics with total NOP and ANP
        """
        # Convert to DataFrame for grouping
        df = pd.DataFrame([
            {
                'sm_code': am.sm,
                'nop': am.nop,
                'anp': am.anp,
                'agent_code': am.agent_code
            }
            for am in agent_metrics
        ])
        
        # Group by SM
        grouped = df.groupby('sm_code').agg({
            'nop': 'sum',
            'anp': 'sum',
            'agent_code': 'count'
        }).reset_index()
        
        grouped.columns = ['sm_code', 'total_nop', 'total_anp', 'agent_count']
        
        # Convert to SMMetrics objects
        sm_metrics = []
        for _, row in grouped.iterrows():
            sm_metrics.append(SMMetrics(
                sm_code=row['sm_code'],
                total_nop=int(row['total_nop']),
                total_anp=float(row['total_anp']),
                agent_count=int(row['agent_count'])
            ))
        
        return sm_metrics
    
    def aggregate_hoa_metrics(
        self, 
        agent_metrics: List[AgentMetrics]
    ) -> List[HOAMetrics]:
        """
        Aggregate metrics by HOA code.
        
        Args:
            agent_metrics: List of agent-level metrics
            
        Returns:
            List of HOAMetrics with total NOP and ANP
        """
        # Convert to DataFrame for grouping
        df = pd.DataFrame([
            {
                'hoa_code': am.hoa,
                'sm': am.sm,
                'nop': am.nop,
                'anp': am.anp
            }
            for am in agent_metrics
        ])
        
        # Group by HOA
        grouped = df.groupby('hoa_code').agg({
            'nop': 'sum',
            'anp': 'sum',
            'sm': 'nunique'  # Count unique SMs
        }).reset_index()
        
        grouped.columns = ['hoa_code', 'total_nop', 'total_anp', 'sm_count']
        
        # Convert to HOAMetrics objects
        hoa_metrics = []
        for _, row in grouped.iterrows():
            hoa_metrics.append(HOAMetrics(
                hoa_code=row['hoa_code'],
                total_nop=int(row['total_nop']),
                total_anp=float(row['total_anp']),
                sm_count=int(row['sm_count'])
            ))
        
        return hoa_metrics
