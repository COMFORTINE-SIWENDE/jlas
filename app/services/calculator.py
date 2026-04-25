"""Incentive calculation service implementing TUCHAPE KAZI 2026 rules."""

from typing import List, Optional, Dict
from collections import defaultdict
from app.schemas.models import AgentMetrics, SMMetrics, AgentIncentive, SMIncentive


class IncentiveCalculator:
    """Calculate incentives according to TUCHAPE KAZI 2026 rules."""
    
    def calculate_agent_base_incentive(self, metrics: AgentMetrics) -> float:
        """
        Calculate agent base incentive using Table 1 rules.
        
        Table 1 Rules:
        - NOP = 0: 0
        - NOP ≥ 1, ANP < 60k: 500 × NOP (max 5,000)
        - NOP ≥ 1, 60k ≤ ANP < 120k: 750 × NOP (max 7,500)
        - NOP ≥ 1, ANP ≥ 120k: 1,000 × NOP (max 10,000)
        
        Args:
            metrics: Agent metrics with NOP and ANP
            
        Returns:
            Base incentive amount
        """
        nop = metrics.nop
        anp = metrics.anp
        
        if nop == 0:
            return 0.0
        
        if anp < 60000:
            return min(500 * nop, 5000)
        elif anp < 120000:
            return min(750 * nop, 7500)
        else:
            return min(1000 * nop, 10000)
    
    def validate_persistency(self, metrics: AgentMetrics) -> tuple[str, str]:
        """
        Validate agent persistency against thresholds.
        
        Thresholds:
        - 2025 persist ≥ 85
        - 2026 persist ≥ 90
        
        Args:
            metrics: Agent metrics with persistency values
            
        Returns:
            Tuple of (status, remarks)
        """
        if metrics.persist_2025 >= 85 and metrics.persist_2026 >= 90:
            return ("OK", "")
        else:
            return ("Check Persistency", "Qualified but check on your persistency")
    
    def calculate_sm_incentive(self, metrics: SMMetrics) -> SMIncentive:
        """
        Calculate SM incentive using Table 2 rules.
        
        Table 2 Rules (highest qualifying tier only):
        - Tier A: NOP ≥ 9, ANP ≥ 800k → 6,000
        - Tier B: NOP ≥ 7, ANP ≥ 600k → 5,000
        - Tier C: NOP ≥ 6, ANP ≥ 500k → 4,000
        - Tier D: NOP ≥ 5, ANP ≥ 400k → 3,000
        - Tier E: NOP ≥ 4, ANP ≥ 300k → 2,500
        - Tier F: NOP ≥ 3, ANP ≥ 200k → 2,000
        
        Args:
            metrics: SM metrics with total NOP and ANP
            
        Returns:
            SMIncentive with tier and incentive amount
        """
        nop = metrics.total_nop
        anp = metrics.total_anp
        
        # Check tiers from highest to lowest
        tiers = [
            ("A", 9, 800000, 6000),
            ("B", 7, 600000, 5000),
            ("C", 6, 500000, 4000),
            ("D", 5, 400000, 3000),
            ("E", 4, 300000, 2500),
            ("F", 3, 200000, 2000),
        ]
        
        for tier_name, min_nop, min_anp, incentive in tiers:
            if nop >= min_nop and anp >= min_anp:
                return SMIncentive(
                    sm_code=metrics.sm_code,
                    total_nop=nop,
                    total_anp=anp,
                    tier=tier_name,
                    incentive=float(incentive)
                )
        
        # No tier qualifies
        return SMIncentive(
            sm_code=metrics.sm_code,
            total_nop=nop,
            total_anp=anp,
            tier=None,
            incentive=0.0
        )
    
    def rank_agents(self, agents: List[AgentMetrics]) -> List[AgentMetrics]:
        """
        Rank agents by NOP descending, then ANP descending.
        
        Args:
            agents: List of agent metrics
            
        Returns:
            Sorted list of agent metrics
        """
        return sorted(agents, key=lambda a: (-a.nop, -a.anp))
    
    def identify_unit_leader(
        self, 
        agents: List[AgentMetrics], 
        sm: str
    ) -> Optional[str]:
        """
        Identify unit leader for a specific SM.
        
        Criteria: NOP ≥ 2 AND ANP ≥ 120,000
        Bonus: 1,000
        
        Args:
            agents: List of all agent metrics
            sm: SM code to find leader for
            
        Returns:
            Agent code of unit leader or None
        """
        # Filter agents in this unit
        unit_agents = [a for a in agents if a.sm == sm]
        
        # Filter eligible agents
        eligible = [a for a in unit_agents if a.nop >= 2 and a.anp >= 120000]
        
        if not eligible:
            return None
        
        # Return top-ranked agent
        leader = self.rank_agents(eligible)[0]
        return leader.agent_code
    
    def identify_branch_leader(
        self, 
        agents: List[AgentMetrics], 
        hoa: str
    ) -> Optional[str]:
        """
        Identify branch leader for a specific HOA.
        
        Criteria: NOP ≥ 2 AND ANP ≥ 240,000
        Bonus: 2,000
        
        Args:
            agents: List of all agent metrics
            hoa: HOA code to find leader for
            
        Returns:
            Agent code of branch leader or None
        """
        # Filter agents in this branch
        branch_agents = [a for a in agents if a.hoa == hoa]
        
        # Filter eligible agents
        eligible = [a for a in branch_agents if a.nop >= 2 and a.anp >= 240000]
        
        if not eligible:
            return None
        
        # Return top-ranked agent
        leader = self.rank_agents(eligible)[0]
        return leader.agent_code
    
    def identify_national_leader(
        self, 
        agents: List[AgentMetrics]
    ) -> Optional[str]:
        """
        Identify national leader.
        
        Criteria: NOP ≥ 2 AND ANP ≥ 360,000
        Bonus: 3,000
        
        Args:
            agents: List of all agent metrics
            
        Returns:
            Agent code of national leader or None
        """
        # Filter eligible agents
        eligible = [a for a in agents if a.nop >= 2 and a.anp >= 360000]
        
        if not eligible:
            return None
        
        # Return top-ranked agent
        leader = self.rank_agents(eligible)[0]
        return leader.agent_code
    
    def identify_leaders(
        self, 
        agent_metrics: List[AgentMetrics]
    ) -> Dict[str, Dict[str, any]]:
        """
        Identify all leaders and calculate cumulative bonuses with persistency check.
        
        Only the top agent qualifies for leadership bonus.
        Persistency check determines if they get the bonus:
        - If persistency passed: Award the bonus
        - If persistency not passed: Qualified but check on persistency (no bonus)
        
        Args:
            agent_metrics: List of all agent metrics
            
        Returns:
            Dict mapping agent_code to leadership info with bonus and qualification status
        """
        leadership_info = {}
        
        # Get unique SMs and HOAs
        unique_sms = set(a.sm for a in agent_metrics)
        unique_hoas = set(a.hoa for a in agent_metrics)
        
        # Unit Leaders (by SM)
        for sm in unique_sms:
            leader_code = self.identify_unit_leader(agent_metrics, sm)
            if leader_code:
                # Get leader's metrics for persistency check
                leader_metrics = next(a for a in agent_metrics if a.agent_code == leader_code)
                persistency_passed = leader_metrics.persist_2025 >= 85 and leader_metrics.persist_2026 >= 90
                
                if leader_code not in leadership_info:
                    leadership_info[leader_code] = {'bonus': 0, 'qualified_for': [], 'persistency_passed': persistency_passed}
                
                if persistency_passed:
                    leadership_info[leader_code]['bonus'] += 1000
                    leadership_info[leader_code]['qualified_for'].append('Unit Leader')
                else:
                    leadership_info[leader_code]['qualified_for'].append('Unit Leader (check persistency)')
        
        # Branch Leaders (by HOA)
        for hoa in unique_hoas:
            leader_code = self.identify_branch_leader(agent_metrics, hoa)
            if leader_code:
                # Get leader's metrics for persistency check
                leader_metrics = next(a for a in agent_metrics if a.agent_code == leader_code)
                persistency_passed = leader_metrics.persist_2025 >= 85 and leader_metrics.persist_2026 >= 90
                
                if leader_code not in leadership_info:
                    leadership_info[leader_code] = {'bonus': 0, 'qualified_for': [], 'persistency_passed': persistency_passed}
                
                if persistency_passed:
                    leadership_info[leader_code]['bonus'] += 2000
                    leadership_info[leader_code]['qualified_for'].append('Branch Leader')
                else:
                    leadership_info[leader_code]['qualified_for'].append('Branch Leader (check persistency)')
        
        # National Leader
        leader_code = self.identify_national_leader(agent_metrics)
        if leader_code:
            # Get leader's metrics for persistency check
            leader_metrics = next(a for a in agent_metrics if a.agent_code == leader_code)
            persistency_passed = leader_metrics.persist_2025 >= 85 and leader_metrics.persist_2026 >= 90
            
            if leader_code not in leadership_info:
                leadership_info[leader_code] = {'bonus': 0, 'qualified_for': [], 'persistency_passed': persistency_passed}
            
            if persistency_passed:
                leadership_info[leader_code]['bonus'] += 3000
                leadership_info[leader_code]['qualified_for'].append('National Leader')
            else:
                leadership_info[leader_code]['qualified_for'].append('National Leader (check persistency)')
        
        return leadership_info
