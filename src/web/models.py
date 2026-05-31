"""Web API 数据模型"""
from pydantic import BaseModel
from typing import Optional


class ExplainRequest(BaseModel):
    drg_code: str
    drg_name: str
    mdc: str
    primary_diagnosis: str
    diagnosis_name: str
    primary_procedure: Optional[str] = None
    procedure_name: Optional[str] = None
    weight: float
    avg_cost: float
    grouping_reason: str
    alternatives: Optional[list[dict]] = []


class ExplainResponse(BaseModel):
    explanation: str
    comparison_card: Optional[str] = None


class AlternativesRequest(BaseModel):
    current_code: str
    current_name: str
    current_weight: float
    alternatives: list[dict]