"""Core domain models for the Insurance Incentive Analytics Engine."""

from datetime import date
from typing import Optional
from pydantic import BaseModel, Field


class PolicyRecord(BaseModel):
    """Single policy record from Excel."""
    
    date: date
    v_policy_no: str
    total_annual_prem: float
    agent_code: str
    sm: str
    hoa: str
    persist_2025: float = Field(ge=0, le=100, description="2025 persistency percentage")
    persist_2026: float = Field(ge=0, le=100, description="2026 persistency percentage")
    vintage: float = Field(ge=0, description="Agent tenure in years")
    product_type: str = Field(description="Conventional, Faida, Faida SP, or Risk")
    anp_growth: float = Field(ge=0, description="ANP growth percentage")
    gwp: float = Field(ge=0, description="Gross written premium")
    frequency: str = Field(description="annual, single, or regular")


class PersistencyThresholds(BaseModel):
    """Customizable persistency thresholds for award eligibility."""
    
    threshold_2025: float = Field(default=70.0, ge=0, le=100, description="2025 persistency threshold")
    threshold_2026: float = Field(default=80.0, ge=0, le=100, description="2026 persistency threshold")


class AgentMetrics(BaseModel):
    """Agent-level aggregated metrics."""
    
    agent_code: str
    sm: str
    hoa: str
    nop: int = Field(ge=0, description="Number of unique policies")
    anp: float = Field(ge=0, description="Annual premium sum")
    persist_2025: float = Field(ge=0, le=100)
    persist_2026: float = Field(ge=0, le=100)
    vintage: float = Field(ge=0, description="Agent tenure in years")
    product_type: str = Field(description="Conventional, Faida, Faida SP, or Risk")
    anp_growth: float = Field(ge=0, description="ANP growth percentage")
    gwp: float = Field(ge=0, description="Gross written premium")
    frequency: str = Field(description="annual, single, or regular")


class SMMetrics(BaseModel):
    """Sales Manager level aggregated metrics."""
    
    sm_code: str
    total_nop: int = Field(ge=0, description="Total NOP from all agents under this SM")
    total_anp: float = Field(ge=0, description="Total ANP from all agents under this SM")
    agent_count: int = Field(ge=0, description="Number of agents under this SM")


class HOAMetrics(BaseModel):
    """Head of Agency level aggregated metrics."""
    
    hoa_code: str
    total_nop: int = Field(ge=0, description="Total NOP from all agents under this HOA")
    total_anp: float = Field(ge=0, description="Total ANP from all agents under this HOA")
    sm_count: int = Field(ge=0, description="Number of SMs under this HOA")


class AgentIncentive(BaseModel):
    """Agent incentive calculation result."""
    
    agent_code: str
    sm: str
    hoa: str
    nop: int
    anp: float
    base_incentive: float = Field(ge=0, description="Base weekly incentive from Table 1")
    leadership_bonus: float = Field(ge=0, description="Leadership bonus (Unit/Branch/National)")
    total_incentive: float = Field(ge=0, description="Base + Leadership bonus")
    persistency_status: str = Field(description="OK or Check Persistency")
    remarks: str = Field(description="Additional remarks about persistency")


class SMIncentive(BaseModel):
    """Sales Manager incentive calculation result."""
    
    sm_code: str
    total_nop: int
    total_anp: float
    tier: Optional[str] = Field(None, description="Tier A-F or None")
    incentive: float = Field(ge=0, description="SM incentive from Table 2")


class LeadershipBoard(BaseModel):
    """Leadership board with top agents at each level."""
    
    unit_leaders: list[tuple[str, str, float]] = Field(
        description="List of (agent_code, sm, bonus) for unit leaders"
    )
    branch_leaders: list[tuple[str, str, float]] = Field(
        description="List of (agent_code, hoa, bonus) for branch leaders"
    )
    national_leader: Optional[tuple[str, float]] = Field(
        None, description="(agent_code, bonus) for national leader"
    )
