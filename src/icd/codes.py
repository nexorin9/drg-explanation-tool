"""ICD 编码数据模型"""
from dataclasses import dataclass
from typing import Optional


@dataclass
class ICD10Code:
    """ICD-10 诊断编码"""
    code: str  # 例如 'E11.9'
    name: str  # 例如 '2型糖尿病 без осложнений'
    chapter: str  # 例如 '内分泌、营养和代谢疾病'
    parent_code: Optional[str] = None


@dataclass
class ICD9CM3Code:
    """ICD-9-CM-3 手术操作编码"""
    code: str  # 例如 '45.41'
    name: str  # 例如 '甲状腺部分切除术'
    category: str  # 例如 '甲状腺手术'
    parent_code: Optional[str] = None


@dataclass
class DRGGrouperInput:
    """DRG 分组器输入"""
    primary_diagnosis: ICD10Code
    secondary_diagnoses: Optional[list[ICD10Code]] = None
    primary_procedure: Optional[ICD9CM3Code] = None
    procedures: Optional[list[ICD9CM3Code]] = None

    def __post_init__(self):
        if self.procedures is None:
            self.procedures = []
        if self.secondary_diagnoses is None:
            self.secondary_diagnoses = []


@dataclass
class DRGGroup:
    """DRG 组"""
    code: str  # 例如 'FR49'
    name: str  # 例如 '糖尿病 WITH 急性并发症'
    mdc_code: str  # 例如 'MDC10'
    mdc_name: str  # 例如 '内分泌、营养和代谢疾病'
    weight: float  # 相对权重
    average_cost: float  # 平均费用


@dataclass
class DRGGroupingResult:
    """DRG 分组结果"""
    input_data: DRGGrouperInput
    assigned_group: DRGGroup
    alternative_groups: list[DRGGroup]  # 备选组列表
    mdc_category: str
    grouping_reason: str  # 简要分组理由
    confidence: float  # 分组置信度