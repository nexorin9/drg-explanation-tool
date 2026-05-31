"""DRG 规则加载器"""
import yaml
from pathlib import Path
from typing import Optional
from src.icd.codes import DRGGroup, ICD10Code, ICD9CM3Code


class DRGRuleLoader:
    def __init__(self, rules_path: str):
        self.rules_path = Path(rules_path)
        self.mdc_map: dict[str, dict] = {}
        self.adrg_map: dict[str, dict] = {}
        self.drg_map: dict[str, DRGGroup] = {}
        self.diagnosis_to_drg: dict[str, list[str]] = {}  # 诊断码→DRG组列表
        self.procedure_to_drg: dict[str, list[str]] = {}  # 手术码→DRG组列表
        self.icd10_map: dict[str, dict] = {}
        self.icd9cm3_map: dict[str, dict] = {}
        self._load()

    def _load(self):
        with open(self.rules_path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)

        # 加载 ICD 映射
        self.icd10_map = data.get('icd10_map', {})
        self.icd9cm3_map = data.get('icd9cm3_map', {})

        # 加载 MDC→ADRG→DRG 结构
        for mdc in data.get('mdc_list', []):
            mdc_code = mdc['code']
            self.mdc_map[mdc_code] = mdc
            for adrg in mdc.get('adrg_list', []):
                adrg_code = adrg['code']
                self.adrg_map[adrg_code] = {**adrg, 'mdc_code': mdc_code, 'mdc_name': mdc['name']}
                for drg in adrg.get('drg_list', []):
                    drg_code = drg['code']
                    drg_group = DRGGroup(
                        code=drg_code,
                        name=drg['name'],
                        mdc_code=mdc_code,
                        mdc_name=mdc['name'],
                        weight=drg.get('weight', 1.0),
                        average_cost=drg.get('average_cost', 0.0)
                    )
                    self.drg_map[drg_code] = drg_group
                    # 建立诊断码→DRG索引
                    for diag in drg.get('primary_diagnosis_codes', []):
                        if diag not in self.diagnosis_to_drg:
                            self.diagnosis_to_drg[diag] = []
                        self.diagnosis_to_drg[diag].append(drg_code)
                    # 建立手术码→DRG索引
                    for proc in drg.get('procedure_codes', []):
                        if proc not in self.procedure_to_drg:
                            self.procedure_to_drg[proc] = []
                        self.procedure_to_drg[proc].append(drg_code)

    def get_drg_group(self, drg_code: str) -> Optional[DRGGroup]:
        return self.drg_map.get(drg_code)

    def get_icd10_info(self, code: str) -> Optional[dict]:
        return self.icd10_map.get(code)

    def get_icd9cm3_info(self, code: str) -> Optional[dict]:
        return self.icd9cm3_map.get(code)