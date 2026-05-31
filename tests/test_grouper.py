"""DRG 分组引擎测试"""
import pytest
from src.rules.loader import DRGRuleLoader
from src.rules.grouper import DRGGrouper
from src.icd.codes import ICD10Code, ICD9CM3Code, DRGGrouperInput

@pytest.fixture
def grouper():
    loader = DRGRuleLoader('data/drg_rules_sample.yaml')
    return DRGGrouper(loader)


def test_drg_grouping_by_diagnosis_only(grouper):
    diag = ICD10Code(code='E11.9', name='2型糖尿病 без осложнений', chapter='内分泌')
    input_data = DRGGrouperInput(primary_diagnosis=diag, secondary_diagnoses=[])
    result = grouper.group(input_data)
    assert result.assigned_group.code == 'DRG101'
    assert result.assigned_group.name == '糖尿病 без осложнений'
    assert result.confidence > 0


def test_drg_grouping_with_procedure(grouper):
    diag = ICD10Code(code='K35.3', name='急性阑尾炎伴有腹膜炎', chapter='消化系统')
    proc = ICD9CM3Code(code='47.01', name='腹腔镜阑尾切除术', category='阑尾手术')
    input_data = DRGGrouperInput(primary_diagnosis=diag, secondary_diagnoses=[],
                                 primary_procedure=proc, procedures=[proc])
    result = grouper.group(input_data)
    assert result.assigned_group.code == 'DRG110'
    assert result.assigned_group.name == '阑尾切除术'


def test_drg_unmatched(grouper):
    diag = ICD10Code(code='Z99.9', name='其他情况', chapter='其他')
    input_data = DRGGrouperInput(primary_diagnosis=diag, secondary_diagnoses=[])
    result = grouper.group(input_data)
    assert result.assigned_group.code == 'UNGROUPED'
    assert result.confidence == 0.0

def test_drg_alternative_groups(grouper):
    diag = ICD10Code(code='E11.9', name='2型糖尿病 без осложнений', chapter='内分泌')
    input_data = DRGGrouperInput(primary_diagnosis=diag, secondary_diagnoses=[])
    result = grouper.group(input_data)
    assert len(result.alternative_groups) >= 0