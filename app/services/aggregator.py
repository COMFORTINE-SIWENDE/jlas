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
        # Group by Agent Code
        grouped = df.groupby('Agent Code').agg({
            'V_POLICY_NO': 'nunique',  # Count unique policies (NOP)
            'TOTAL_ANNUAL_PREM': 'sum',  # Sum annual premium (ANP)
            'sm': 'first',  # Preserve SM association
            'hoa': 'first',  # Preserve HOA association
            '2025 persist': 'first',  # Take first persistency value
            '2026 persist': 'first'
        }).reset_index()
        
        # Rename columns
        grouped.columns = [
            'agent_code', 'nop', 'anp', 'sm', 'hoa', 
            'persist_2025', 'persist_2026'
        ]
        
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
                persist_2026=float(row['persist_2026'])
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
