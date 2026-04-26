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
    
    def calculate_weekly_award(self, anp: float) -> float:
        """
        Calculate weekly award based on ANP tier (no vintage check).
        
        Weekly Award Rules:
        - ANP < 60,000: 500 KSH (max 5,000/week)
        - ANP 60,000-119,999: 750 KSH (max 7,500/week)
        - ANP ≥ 120,000: 1,000 KSH (max 10,000/week)
        
        Args:
            anp: Annual premium amount
            
        Returns:
            Weekly award amount
        """
        if anp < 60000:
            return 500.0
        elif anp < 120000:
            return 750.0
        else:
            return 1000.0
    
    def identify_weekly_unit_leader(
        self,
        agents: List[AgentMetrics],
        sm: str
    ) -> Optional[str]:
        """
        Identify weekly unit leader for a specific SM.
        
        Criteria: NOP ≥ 2 AND ANP ≥ 120,000
        Bonus: 1,000 KSH
        
        Args:
            agents: List of all agent metrics
            sm: SM code to find leader for
            
        Returns:
            Agent code of unit leader or None
        """
        unit_agents = [a for a in agents if a.sm == sm]
        eligible = [a for a in unit_agents if a.nop >= 2 and a.anp >= 120000]
        
        if not eligible:
            return None
        
        leader = self.rank_agents(eligible)[0]
        return leader.agent_code
    
    def identify_weekly_branch_leader(
        self,
        agents: List[AgentMetrics],
        hoa: str
    ) -> Optional[str]:
        """
        Identify weekly branch leader for a specific HOA.
        
        Criteria: NOP ≥ 2 AND ANP ≥ 240,000
        Bonus: 2,000 KSH
        
        Args:
            agents: List of all agent metrics
            hoa: HOA code to find leader for
            
        Returns:
            Agent code of branch leader or None
        """
        branch_agents = [a for a in agents if a.hoa == hoa]
        eligible = [a for a in branch_agents if a.nop >= 2 and a.anp >= 240000]
        
        if not eligible:
            return None
        
        leader = self.rank_agents(eligible)[0]
        return leader.agent_code
    
    def identify_weekly_national_leader(
        self,
        agents: List[AgentMetrics]
    ) -> Optional[str]:
        """
        Identify weekly national leader.
        
        Criteria: NOP ≥ 2 AND ANP ≥ 360,000
        Bonus: 3,000 KSH
        
        Args:
            agents: List of all agent metrics
            
        Returns:
            Agent code of national leader or None
        """
        eligible = [a for a in agents if a.nop >= 2 and a.anp >= 360000]
        
        if not eligible:
            return None
        
        leader = self.rank_agents(eligible)[0]
        return leader.agent_code
    
    def identify_weekly_leaders(
        self,
        agent_metrics: List[AgentMetrics],
        persistency_threshold_2025: float = 70.0,
        persistency_threshold_2026: float = 80.0
    ) -> Dict[str, Dict[str, any]]:
        """
        Identify all weekly leaders and calculate cumulative bonuses with customizable persistency check.
        
        Args:
            agent_metrics: List of all agent metrics
            persistency_threshold_2025: Customizable 2025 persistency threshold (default 70%)
            persistency_threshold_2026: Customizable 2026 persistency threshold (default 80%)
            
        Returns:
            Dict mapping agent_code to leadership info with bonus and qualification status
        """
        leadership_info = {}
        
        unique_sms = set(a.sm for a in agent_metrics)
        unique_hoas = set(a.hoa for a in agent_metrics)
        
        # Unit Leaders (by SM)
        for sm in unique_sms:
            leader_code = self.identify_weekly_unit_leader(agent_metrics, sm)
            if leader_code:
                leader_metrics = next(a for a in agent_metrics if a.agent_code == leader_code)
                persistency_passed = (
                    leader_metrics.persist_2025 >= persistency_threshold_2025 and
                    leader_metrics.persist_2026 >= persistency_threshold_2026
                )
                
                if leader_code not in leadership_info:
                    leadership_info[leader_code] = {
                        'bonus': 0,
                        'qualified_for': [],
                        'persistency_passed': persistency_passed
                    }
                
                if persistency_passed:
                    leadership_info[leader_code]['bonus'] += 1000
                    leadership_info[leader_code]['qualified_for'].append('Unit Leader')
                else:
                    leadership_info[leader_code]['qualified_for'].append('Unit Leader (check persistency)')
        
        # Branch Leaders (by HOA)
        for hoa in unique_hoas:
            leader_code = self.identify_weekly_branch_leader(agent_metrics, hoa)
            if leader_code:
                leader_metrics = next(a for a in agent_metrics if a.agent_code == leader_code)
                persistency_passed = (
                    leader_metrics.persist_2025 >= persistency_threshold_2025 and
                    leader_metrics.persist_2026 >= persistency_threshold_2026
                )
                
                if leader_code not in leadership_info:
                    leadership_info[leader_code] = {
                        'bonus': 0,
                        'qualified_for': [],
                        'persistency_passed': persistency_passed
                    }
                
                if persistency_passed:
                    leadership_info[leader_code]['bonus'] += 2000
                    leadership_info[leader_code]['qualified_for'].append('Branch Leader')
                else:
                    leadership_info[leader_code]['qualified_for'].append('Branch Leader (check persistency)')
        
        # National Leader
        leader_code = self.identify_weekly_national_leader(agent_metrics)
        if leader_code:
            leader_metrics = next(a for a in agent_metrics if a.agent_code == leader_code)
            persistency_passed = (
                leader_metrics.persist_2025 >= persistency_threshold_2025 and
                leader_metrics.persist_2026 >= persistency_threshold_2026
            )
            
            if leader_code not in leadership_info:
                leadership_info[leader_code] = {
                    'bonus': 0,
                    'qualified_for': [],
                    'persistency_passed': persistency_passed
                }
            
            if persistency_passed:
                leadership_info[leader_code]['bonus'] += 3000
                leadership_info[leader_code]['qualified_for'].append('National Leader')
            else:
                leadership_info[leader_code]['qualified_for'].append('National Leader (check persistency)')
        
        return leadership_info

    def calculate_nops_award_conventional(
        self,
        nop: int,
        vintage: float
    ) -> float:
        """
        Calculate NOPS award for Conventional product.
        
        Rules:
        - Vintage < 1 year, min 2 NOPS: 1,000 KSH
        - Vintage < 1 year, min 4 NOPS: 2,000 KSH
        - No vintage check, min 5 NOPS: 3,000 KSH
        
        Args:
            nop: Number of policies
            vintage: Agent tenure in years
            
        Returns:
            NOPS award amount
        """
        if vintage < 1:  # New agent
            if nop >= 4:
                return 2000.0
            elif nop >= 2:
                return 1000.0
        else:  # Established agent
            if nop >= 5:
                return 3000.0
        return 0.0
    
    def calculate_nops_award_faida(
        self,
        nop: int,
        vintage: float
    ) -> float:
        """
        Calculate NOPS award for Faida/Faida SP products.
        
        Rules:
        - Vintage < 1 year, min 2 NOPS: 500 KSH
        - Vintage < 1 year, min 4 NOPS: 1,000 KSH
        - No vintage check, min 5 NOPS: 1,500 KSH
        
        Args:
            nop: Number of policies
            vintage: Agent tenure in years
            
        Returns:
            NOPS award amount
        """
        if vintage < 1:  # New agent
            if nop >= 4:
                return 1000.0
            elif nop >= 2:
                return 500.0
        else:  # Established agent
            if nop >= 5:
                return 1500.0
        return 0.0
    
    def calculate_nops_award_risk(self, nop: int) -> float:
        """
        Calculate NOPS award for Risk product (no vintage check).
        
        Rules:
        - Min 4 NOPS: 1,000 KSH
        - Min 5 NOPS: 1,500 KSH
        
        Args:
            nop: Number of policies
            
        Returns:
            NOPS award amount
        """
        if nop >= 5:
            return 1500.0
        elif nop >= 4:
            return 1000.0
        return 0.0
    
    def identify_nops_unit_leader_conventional(
        self,
        agents: List[AgentMetrics],
        sm: str
    ) -> Optional[str]:
        """
        Identify NOPS unit leader for Conventional product.
        
        Criteria: min 4 NOPS, min 200k ANP
        Bonus: 1,000 KSH
        
        Args:
            agents: List of all agent metrics
            sm: SM code to find leader for
            
        Returns:
            Agent code of unit leader or None
        """
        unit_agents = [a for a in agents if a.sm == sm and a.product_type == "Conventional"]
        eligible = [a for a in unit_agents if a.nop >= 4 and a.anp >= 200000]
        
        if not eligible:
            return None
        
        leader = self.rank_agents(eligible)[0]
        return leader.agent_code
    
    def identify_nops_branch_leader_conventional(
        self,
        agents: List[AgentMetrics],
        hoa: str
    ) -> Optional[str]:
        """
        Identify NOPS branch leader for Conventional product.
        
        Criteria: min 5 NOPS, min 250k ANP
        Bonus: 2,000 KSH
        
        Args:
            agents: List of all agent metrics
            hoa: HOA code to find leader for
            
        Returns:
            Agent code of branch leader or None
        """
        branch_agents = [a for a in agents if a.hoa == hoa and a.product_type == "Conventional"]
        eligible = [a for a in branch_agents if a.nop >= 5 and a.anp >= 250000]
        
        if not eligible:
            return None
        
        leader = self.rank_agents(eligible)[0]
        return leader.agent_code
    
    def identify_nops_national_leader_conventional(
        self,
        agents: List[AgentMetrics]
    ) -> Optional[str]:
        """
        Identify NOPS national leader for Conventional product.
        
        Criteria: min 6 NOPS, min 300k ANP
        Bonus: 3,000 KSH
        
        Args:
            agents: List of all agent metrics
            
        Returns:
            Agent code of national leader or None
        """
        eligible = [a for a in agents if a.product_type == "Conventional" and a.nop >= 6 and a.anp >= 300000]
        
        if not eligible:
            return None
        
        leader = self.rank_agents(eligible)[0]
        return leader.agent_code
    
    def identify_nops_unit_leader_faida(
        self,
        agents: List[AgentMetrics],
        sm: str
    ) -> Optional[str]:
        """
        Identify NOPS unit leader for Faida/Faida SP products.
        
        Criteria: min 4 NOPS, min 240k ANP
        Bonus: 1,000 KSH
        
        Args:
            agents: List of all agent metrics
            sm: SM code to find leader for
            
        Returns:
            Agent code of unit leader or None
        """
        unit_agents = [a for a in agents if a.sm == sm and a.product_type in ["Faida", "Faida SP"]]
        eligible = [a for a in unit_agents if a.nop >= 4 and a.anp >= 240000]
        
        if not eligible:
            return None
        
        leader = self.rank_agents(eligible)[0]
        return leader.agent_code
    
    def identify_nops_branch_leader_faida(
        self,
        agents: List[AgentMetrics],
        hoa: str
    ) -> Optional[str]:
        """
        Identify NOPS branch leader for Faida/Faida SP products.
        
        Criteria: min 5 NOPS, min 300k ANP
        Bonus: 2,000 KSH
        
        Args:
            agents: List of all agent metrics
            hoa: HOA code to find leader for
            
        Returns:
            Agent code of branch leader or None
        """
        branch_agents = [a for a in agents if a.hoa == hoa and a.product_type in ["Faida", "Faida SP"]]
        eligible = [a for a in branch_agents if a.nop >= 5 and a.anp >= 300000]
        
        if not eligible:
            return None
        
        leader = self.rank_agents(eligible)[0]
        return leader.agent_code
    
    def identify_nops_national_leader_faida(
        self,
        agents: List[AgentMetrics]
    ) -> Optional[str]:
        """
        Identify NOPS national leader for Faida/Faida SP products.
        
        Criteria: min 6 NOPS, min 360k ANP
        Bonus: 3,000 KSH
        
        Args:
            agents: List of all agent metrics
            
        Returns:
            Agent code of national leader or None
        """
        eligible = [a for a in agents if a.product_type in ["Faida", "Faida SP"] and a.nop >= 6 and a.anp >= 360000]
        
        if not eligible:
            return None
        
        leader = self.rank_agents(eligible)[0]
        return leader.agent_code

    def calculate_anp_award_conventional(
        self,
        anp: float,
        anp_growth: float,
        vintage: float,
        frequency: str
    ) -> float:
        """
        Calculate ANP award for Conventional product.
        
        Rules:
        - Vintage < 1 year, ANP 100k-199k: 1,000 KSH
        - ANP 200k-299k with ≥20% growth: 2,000 KSH
        - ANP 300k-399k with ≥20% growth: 3,000 KSH
        - ANP 400k-599k with ≥20% growth: 4,000 KSH
        - ANP 600k-999k with ≥20% growth: 6,000 KSH
        - ANP ≥ 1M with ≥20% growth: 8,000 KSH
        - Frequency annual/single: 1% of ANP
        
        Args:
            anp: Annual premium amount
            anp_growth: ANP growth percentage
            vintage: Agent tenure in years
            frequency: Payment frequency
            
        Returns:
            ANP award amount
        """
        # Vintage < 1 year, ANP 100k-199k
        if vintage < 1 and 100000 <= anp < 200000:
            return 1000.0
        
        # Growth-based awards (require 20% growth)
        if anp_growth >= 20:
            if 200000 <= anp < 300000:
                return 2000.0
            elif 300000 <= anp < 400000:
                return 3000.0
            elif 400000 <= anp < 600000:
                return 4000.0
            elif 600000 <= anp < 1000000:
                return 6000.0
            elif anp >= 1000000:
                return 8000.0
        
        # Frequency-based awards (annual or single)
        if frequency in ["annual", "single"]:
            return anp * 0.01  # 1% of ANP
        
        return 0.0
    
    def calculate_anp_award_faida(
        self,
        anp: float,
        anp_growth: float,
        vintage: float
    ) -> float:
        """
        Calculate ANP award for Faida product.
        
        Rules:
        - Vintage < 1 year, ANP 100k-199k: 500 KSH
        - ANP 200k-299k with ≥20% growth: 1,000 KSH
        - ANP 300k-399k with ≥20% growth: 1,500 KSH
        - ANP 400k-599k with ≥20% growth: 2,000 KSH
        - ANP 600k-999k with ≥20% growth: 3,000 KSH
        - ANP ≥ 1M with ≥20% growth: 4,000 KSH
        
        Args:
            anp: Annual premium amount
            anp_growth: ANP growth percentage
            vintage: Agent tenure in years
            
        Returns:
            ANP award amount
        """
        # Vintage < 1 year, ANP 100k-199k
        if vintage < 1 and 100000 <= anp < 200000:
            return 500.0
        
        # Growth-based awards (require 20% growth)
        if anp_growth >= 20:
            if 200000 <= anp < 300000:
                return 1000.0
            elif 300000 <= anp < 400000:
                return 1500.0
            elif 400000 <= anp < 600000:
                return 2000.0
            elif 600000 <= anp < 1000000:
                return 3000.0
            elif anp >= 1000000:
                return 4000.0
        
        return 0.0
    
    def calculate_anp_award_faida_sp(
        self,
        anp: float,
        gwp: float
    ) -> float:
        """
        Calculate ANP award for Faida SP product.
        
        Rules:
        - ANP < 1M: 1% of ANP
        - ANP ≥ 1M: 1% of GWP
        
        Args:
            anp: Annual premium amount
            gwp: Gross written premium
            
        Returns:
            ANP award amount
        """
        if anp < 1000000:
            return anp * 0.01  # 1% of ANP
        else:
            return gwp * 0.01  # 1% of GWP
    
    def calculate_anp_award_risk(self, anp: float) -> float:
        """
        Calculate ANP award for Risk product.
        
        Rules:
        - ANP 10k-29k: 500 KSH
        - ANP 30k-59k: 1,000 KSH
        - ANP 60k-99k: 1,500 KSH
        - ANP ≥ 100k: 2,000 KSH
        
        Args:
            anp: Annual premium amount
            
        Returns:
            ANP award amount
        """
        if 10000 <= anp < 30000:
            return 500.0
        elif 30000 <= anp < 60000:
            return 1000.0
        elif 60000 <= anp < 100000:
            return 1500.0
        elif anp >= 100000:
            return 2000.0
        return 0.0
    
    def identify_anp_unit_leader_conventional(
        self,
        agents: List[AgentMetrics],
        sm: str
    ) -> Optional[str]:
        """
        Identify ANP unit leader for Conventional product.
        
        Criteria: min 2 NOPS, min 300k ANP, ≥20% growth
        Bonus: 1,000 KSH
        
        Args:
            agents: List of all agent metrics
            sm: SM code to find leader for
            
        Returns:
            Agent code of unit leader or None
        """
        unit_agents = [a for a in agents if a.sm == sm and a.product_type == "Conventional"]
        eligible = [a for a in unit_agents if a.nop >= 2 and a.anp >= 300000 and a.anp_growth >= 20]
        
        if not eligible:
            return None
        
        # Rank by ANP descending, then NOP descending
        leader = sorted(eligible, key=lambda a: (-a.anp, -a.nop))[0]
        return leader.agent_code
    
    def identify_anp_branch_leader_conventional(
        self,
        agents: List[AgentMetrics],
        hoa: str
    ) -> Optional[str]:
        """
        Identify ANP branch leader for Conventional product.
        
        Criteria: min 2 NOPS, min 500k ANP, ≥20% growth
        Bonus: 2,000 KSH
        
        Args:
            agents: List of all agent metrics
            hoa: HOA code to find leader for
            
        Returns:
            Agent code of branch leader or None
        """
        branch_agents = [a for a in agents if a.hoa == hoa and a.product_type == "Conventional"]
        eligible = [a for a in branch_agents if a.nop >= 2 and a.anp >= 500000 and a.anp_growth >= 20]
        
        if not eligible:
            return None
        
        leader = sorted(eligible, key=lambda a: (-a.anp, -a.nop))[0]
        return leader.agent_code
    
    def identify_anp_national_leader_conventional(
        self,
        agents: List[AgentMetrics]
    ) -> Optional[str]:
        """
        Identify ANP national leader for Conventional product.
        
        Criteria: min 2 NOPS, min 1M ANP, ≥20% growth
        Bonus: 3,000 KSH
        
        Args:
            agents: List of all agent metrics
            
        Returns:
            Agent code of national leader or None
        """
        eligible = [a for a in agents if a.product_type == "Conventional" and a.nop >= 2 and a.anp >= 1000000 and a.anp_growth >= 20]
        
        if not eligible:
            return None
        
        leader = sorted(eligible, key=lambda a: (-a.anp, -a.nop))[0]
        return leader.agent_code
    
    def identify_anp_unit_leader_faida(
        self,
        agents: List[AgentMetrics],
        sm: str
    ) -> Optional[str]:
        """
        Identify ANP unit leader for Faida product.
        
        Criteria: min 2 NOPS, min 300k ANP, ≥20% growth
        Bonus: 1,000 KSH
        
        Args:
            agents: List of all agent metrics
            sm: SM code to find leader for
            
        Returns:
            Agent code of unit leader or None
        """
        unit_agents = [a for a in agents if a.sm == sm and a.product_type == "Faida"]
        eligible = [a for a in unit_agents if a.nop >= 2 and a.anp >= 300000 and a.anp_growth >= 20]
        
        if not eligible:
            return None
        
        leader = sorted(eligible, key=lambda a: (-a.anp, -a.nop))[0]
        return leader.agent_code
    
    def identify_anp_branch_leader_faida(
        self,
        agents: List[AgentMetrics],
        hoa: str
    ) -> Optional[str]:
        """
        Identify ANP branch leader for Faida product.
        
        Criteria: min 2 NOPS, min 600k ANP, ≥20% growth
        Bonus: 2,000 KSH
        
        Args:
            agents: List of all agent metrics
            hoa: HOA code to find leader for
            
        Returns:
            Agent code of branch leader or None
        """
        branch_agents = [a for a in agents if a.hoa == hoa and a.product_type == "Faida"]
        eligible = [a for a in branch_agents if a.nop >= 2 and a.anp >= 600000 and a.anp_growth >= 20]
        
        if not eligible:
            return None
        
        leader = sorted(eligible, key=lambda a: (-a.anp, -a.nop))[0]
        return leader.agent_code
    
    def identify_anp_national_leader_faida(
        self,
        agents: List[AgentMetrics]
    ) -> Optional[str]:
        """
        Identify ANP national leader for Faida product.
        
        Criteria: min 2 NOPS, min 1M ANP, ≥20% growth
        Bonus: 3,000 KSH
        
        Args:
            agents: List of all agent metrics
            
        Returns:
            Agent code of national leader or None
        """
        eligible = [a for a in agents if a.product_type == "Faida" and a.nop >= 2 and a.anp >= 1000000 and a.anp_growth >= 20]
        
        if not eligible:
            return None
        
        leader = sorted(eligible, key=lambda a: (-a.anp, -a.nop))[0]
        return leader.agent_code
    
    def identify_anp_unit_leader_faida_sp(
        self,
        agents: List[AgentMetrics],
        sm: str
    ) -> Optional[str]:
        """
        Identify ANP unit leader for Faida SP product.
        
        Criteria: min 2 NOPS, min 300k ANP, ≥20% growth
        Bonus: 1,000 KSH
        
        Args:
            agents: List of all agent metrics
            sm: SM code to find leader for
            
        Returns:
            Agent code of unit leader or None
        """
        unit_agents = [a for a in agents if a.sm == sm and a.product_type == "Faida SP"]
        eligible = [a for a in unit_agents if a.nop >= 2 and a.anp >= 300000 and a.anp_growth >= 20]
        
        if not eligible:
            return None
        
        leader = sorted(eligible, key=lambda a: (-a.anp, -a.nop))[0]
        return leader.agent_code
    
    def identify_anp_branch_leader_faida_sp(
        self,
        agents: List[AgentMetrics],
        hoa: str
    ) -> Optional[str]:
        """
        Identify ANP branch leader for Faida SP product.
        
        Criteria: min 2 NOPS, min 600k ANP, ≥20% growth
        Bonus: 2,000 KSH
        
        Args:
            agents: List of all agent metrics
            hoa: HOA code to find leader for
            
        Returns:
            Agent code of branch leader or None
        """
        branch_agents = [a for a in agents if a.hoa == hoa and a.product_type == "Faida SP"]
        eligible = [a for a in branch_agents if a.nop >= 2 and a.anp >= 600000 and a.anp_growth >= 20]
        
        if not eligible:
            return None
        
        leader = sorted(eligible, key=lambda a: (-a.anp, -a.nop))[0]
        return leader.agent_code
    
    def identify_anp_national_leader_faida_sp(
        self,
        agents: List[AgentMetrics]
    ) -> Optional[str]:
        """
        Identify ANP national leader for Faida SP product.
        
        Criteria: min 2 NOPS, min 1M ANP, ≥20% growth
        Bonus: 3,000 KSH
        
        Args:
            agents: List of all agent metrics
            
        Returns:
            Agent code of national leader or None
        """
        eligible = [a for a in agents if a.product_type == "Faida SP" and a.nop >= 2 and a.anp >= 1000000 and a.anp_growth >= 20]
        
        if not eligible:
            return None
        
        leader = sorted(eligible, key=lambda a: (-a.anp, -a.nop))[0]
        return leader.agent_code

    def calculate_growth_award(self, anp_growth: float) -> float:
        """
        Calculate award based on ANP growth percentage.
        
        Rules:
        - Growth 100%-199%: 2,000 KSH
        - Growth 200%-299%: 3,000 KSH
        - Growth 300%-399%: 4,000 KSH
        - Growth 400%-499%: 5,000 KSH
        - Growth ≥ 500%: 6,000 KSH
        
        Args:
            anp_growth: ANP growth percentage
            
        Returns:
            Growth award amount
        """
        if anp_growth >= 500:
            return 6000.0
        elif anp_growth >= 400:
            return 5000.0
        elif anp_growth >= 300:
            return 4000.0
        elif anp_growth >= 200:
            return 3000.0
        elif anp_growth >= 100:
            return 2000.0
        return 0.0
    
    def calculate_top_achievers_award(self, nop: int, anp: float) -> float:
        """
        Calculate Top Achievers Club award.
        
        Criteria: NOPS ≥ 5 OR ANP ≥ 300,000
        Award: 1,000 KSH
        
        Args:
            nop: Number of policies
            anp: Annual premium amount
            
        Returns:
            Top Achievers Club award amount
        """
        if nop >= 5 or anp >= 300000:
            return 1000.0
        return 0.0

    def validate_persistency_custom(
        self,
        metrics: AgentMetrics,
        threshold_2025: float = 70.0,
        threshold_2026: float = 80.0
    ) -> tuple[str, str]:
        """
        Validate agent persistency against customizable thresholds.
        
        Args:
            metrics: Agent metrics with persistency values
            threshold_2025: Customizable 2025 persistency threshold (default 70%)
            threshold_2026: Customizable 2026 persistency threshold (default 80%)
            
        Returns:
            Tuple of (status, remarks)
        """
        if metrics.persist_2025 >= threshold_2025 and metrics.persist_2026 >= threshold_2026:
            return ("OK", "")
        else:
            return ("Check Persistency", "Qualified wst persistency")
