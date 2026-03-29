from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

class Vendor(BaseModel):
    id: int
    name: str
    price: float
    reliability: float # 0.0 to 1.0
    delivery_time: int # in days

class Expense(BaseModel):
    id: int
    month: str
    category: str
    amount: float

class Sale(BaseModel):
    id: int
    pipeline_stage: str
    expected_revenue: float
    conversion_rate: float

class AuditLog(BaseModel):
    id: Optional[int] = None
    timestamp: str
    step: str
    details: str
    impact: str = "0"
    reason: str = ""

class WorkflowState(BaseModel):
    status: str
    issues_detected: List[Dict[str, Any]] = Field(default_factory=list)
    decisions_made: List[Dict[str, Any]] = Field(default_factory=list)
    actions_taken: List[Dict[str, Any]] = Field(default_factory=list)
    financial_impact: float = 0.0
    revenue_recovered: float = 0.0
    efficiency_improvement: str = ""
    audit_trail: List[AuditLog] = Field(default_factory=list)
