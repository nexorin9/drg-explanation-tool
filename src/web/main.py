"""FastAPI Web 服务"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
from src.rules.loader import DRGRuleLoader
from src.rules.grouper import DRGGrouper
from src.llm.explainer import LLMExplainer
from src.icd.codes import ICD10Code, ICD9CM3Code, DRGGrouperInput, DRGGroup
from src.web.models import ExplainRequest

app = FastAPI(title='DRG 分组结果可解释性工具 API')

# 全局实例（生产环境用 DI）
RULES_PATH = 'data/drg_rules_sample.yaml'
rule_loader = None
grouper = None
explainer = None


def get_grouper():
    global rule_loader, grouper, explainer
    if grouper is None:
        rule_loader = DRGRuleLoader(RULES_PATH)
        grouper = DRGGrouper(rule_loader)
        explainer = LLMExplainer()
    return grouper, explainer


class GroupRequest(BaseModel):
    primary_diagnosis: str
    diagnosis_name: Optional[str] = ''
    secondary_diagnoses: Optional[list[str]] = []
    primary_procedure: Optional[str] = None
    procedure_name: Optional[str] = None
    procedures: Optional[list[str]] = []


class BatchItem(BaseModel):
    primary_diagnosis: str
    diagnosis_name: Optional[str] = ''
    procedures: Optional[list[str]] = []


class BatchRequest(BaseModel):
    items: list[BatchItem]


class DRGResultResponse(BaseModel):
    drg_code: str
    drg_name: str
    mdc: str
    weight: float
    avg_cost: float
    confidence: float
    grouping_reason: str
    explanation: str
    alternatives: Optional[list[dict]] = []


@app.post('/group', response_model=DRGResultResponse)
def group_drg(req: GroupRequest):
    """DRG 分组接口"""
    grouper, explainer = get_grouper()

    diag = ICD10Code(code=req.primary_diagnosis, name=req.diagnosis_name or req.primary_diagnosis, chapter='')
    procs = []
    for pc in req.procedures:
        proc_info = rule_loader.get_icd9cm3_info(pc) if rule_loader else None
        procs.append(ICD9CM3Code(code=pc, name=proc_info.get('name', pc) if proc_info else pc, category=''))
    primary_proc = procs[0] if procs else None
    input_data = DRGGrouperInput(primary_diagnosis=diag, secondary_diagnoses=[],
                                 primary_procedure=primary_proc, procedures=procs)
    result = grouper.group(input_data)
    explanation = explainer.generate_explanation(result)
    alternatives = [
        {'code': a.code, 'name': a.name, 'weight': a.weight, 'avg_cost': a.average_cost}
        for a in result.alternative_groups
    ]
    return DRGResultResponse(
        drg_code=result.assigned_group.code,
        drg_name=result.assigned_group.name,
        mdc=result.assigned_group.mdc_name,
        weight=result.assigned_group.weight,
        avg_cost=result.assigned_group.average_cost,
        confidence=result.confidence,
        grouping_reason=result.grouping_reason,
        explanation=explanation,
        alternatives=alternatives
    )


@app.get('/health')
def health():
    return {'status': 'ok'}


@app.post('/explain', response_model=dict)
def explain_drg(req: ExplainRequest):
    """LLM 解释接口"""
    _, explainer = get_grouper()
    fake_result = type('FakeResult', (), {
        'assigned_group': DRGGroup(
            code=req.drg_code, name=req.drg_name,
            mdc_code='', mdc_name=req.mdc,
            weight=req.weight, average_cost=req.avg_cost),
        'input_data': type('InputData', (), {
            'primary_diagnosis': ICD10Code(code=req.primary_diagnosis, name=req.diagnosis_name, chapter=''),
            'procedures': [ICD9CM3Code(code=req.primary_procedure or '', name=req.procedure_name or '', category='')]
        })(),
        'grouping_reason': req.grouping_reason,
        'alternative_groups': [DRGGroup(code=a['code'], name=a['name'], mdc_code='', mdc_name='', weight=a['weight'], average_cost=a['avg_cost']) for a in (req.alternatives or [])]
    })()
    explanation = explainer.generate_explanation(fake_result)
    comparison = explainer.generate_comparison_card(fake_result) if req.alternatives else None
    return {'explanation': explanation, 'comparison_card': comparison}


@app.post('/batch', response_model=list[DRGResultResponse])
def batch_group(req: BatchRequest):
    """批量 DRG 分组接口"""
    grouper, explainer = get_grouper()
    results = []
    for item in req.items:
        diag = ICD10Code(code=item.primary_diagnosis, name=item.diagnosis_name or item.primary_diagnosis, chapter='')
        procs = []
        for pc in (item.procedures or []):
            proc_info = rule_loader.get_icd9cm3_info(pc) if rule_loader else None
            procs.append(ICD9CM3Code(code=pc, name=proc_info.get('name', pc) if proc_info else pc, category=''))
        primary_proc = procs[0] if procs else None
        input_data = DRGGrouperInput(primary_diagnosis=diag, secondary_diagnoses=[],
                                     primary_procedure=primary_proc, procedures=procs)
        result = grouper.group(input_data)
        explanation = explainer.generate_explanation(result)
        alternatives = [
            {'code': a.code, 'name': a.name, 'weight': a.weight, 'avg_cost': a.average_cost}
            for a in result.alternative_groups
        ]
        results.append(DRGResultResponse(
            drg_code=result.assigned_group.code, drg_name=result.assigned_group.name,
            mdc=result.assigned_group.mdc_name, weight=result.assigned_group.weight,
            avg_cost=result.assigned_group.average_cost, confidence=result.confidence,
            grouping_reason=result.grouping_reason, explanation=explanation, alternatives=alternatives
        ))
    return results


if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='0.0.0.0', port=8000)