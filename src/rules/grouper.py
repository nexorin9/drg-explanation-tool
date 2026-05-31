"""DRG 分组引擎"""
from typing import Optional
from src.icd.codes import (
    DRGGrouperInput, DRGGroupingResult, DRGGroup, ICD10Code, ICD9CM3Code
)
from src.rules.loader import DRGRuleLoader


class DRGGrouper:
    def __init__(self, rule_loader: DRGRuleLoader):
        self.loader = rule_loader

    def group(self, input_data: DRGGrouperInput) -> DRGGroupingResult:
        primary_diag = input_data.primary_diagnosis
        procedures = input_data.procedures or []

        secondary_diags = input_data.secondary_diagnoses or []

        # Step 1: 根据主诊断找到所有候选 DRG
        candidates = self._find_candidates_by_diagnosis(primary_diag)

        # Step 2: 如果有手术，按手术进一步筛选
        if procedures:
            candidates = self._filter_by_procedures(candidates, procedures)

        # Step 3: 按分组优先级排序（先精确匹配手术，再模糊匹配诊断）
        ranked = self._rank_candidates(candidates, primary_diag, procedures, secondary_diags)

        if not ranked:
            return self._build_ungrouped_result(input_data)

        main_group = ranked[0]
        alt_groups = ranked[1:6]  # 最多 5 个备选组

        return DRGGroupingResult(
            input_data=input_data,
            assigned_group=main_group,
            alternative_groups=alt_groups,
            mdc_category=main_group.mdc_name,
            grouping_reason=self._build_grouping_reason(main_group, primary_diag, procedures),
            confidence=0.95 if len(ranked) == 1 else 0.80
        )

    def _find_candidates_by_diagnosis(self, diag: ICD10Code) -> list[DRGGroup]:
        candidates = []
        diag_code = diag.code
        if diag_code in self.loader.diagnosis_to_drg:
            for drg_code in self.loader.diagnosis_to_drg[diag_code]:
                drg = self.loader.get_drg_group(drg_code)
                if drg:
                    candidates.append(drg)
        return candidates

    def _filter_by_procedures(self, candidates: list[DRGGroup], procedures: list[ICD9CM3Code]) -> list[DRGGroup]:
        proc_codes = [p.code for p in procedures]
        filtered = []
        for drg in candidates:
            drg_info = self._get_drg_info(drg.code)
            if drg_info and 'procedure_codes' in drg_info:
                if any(pc in proc_codes for pc in drg_info['procedure_codes']):
                    filtered.append(drg)
        return filtered or candidates

    def _rank_candidates(self, candidates: list[DRGGroup], primary_diag: ICD10Code,
                         procedures: list[ICD9CM3Code], secondary_diags: list[ICD10Code]) -> list[DRGGroup]:
        def sort_key(drg):
            drg_info = self._get_drg_info(drg.code)
            has_proc = 1 if procedures and 'procedure_codes' in drg_info else 0
            return (has_proc, drg.weight)
        return sorted(candidates, key=sort_key, reverse=True)

    def _get_drg_info(self, drg_code: str) -> Optional[dict]:
        for mdc in self.loader.mdc_map.values():
            for adrg in mdc.get('adrg_list', []):
                for drg in adrg.get('drg_list', []):
                    if drg['code'] == drg_code:
                        return drg
        return None

    def _build_grouping_reason(self, group: DRGGroup, primary_diag: ICD10Code,
                               procedures: list[ICD9CM3Code]) -> str:
        reasons = [f'主诊断 {primary_diag.code}（{primary_diag.name}）']
        if procedures:
            proc_names = [f"{p.code}{p.name}" for p in procedures]
            reasons.append(f'手术操作：{"、".join(proc_names)}')
        reasons.append(f'分组至 DRG {group.code}（{group.name}），MDC分类：{group.mdc_name}')
        return '；'.join(reasons)

    def _build_ungrouped_result(self, input_data: DRGGrouperInput) -> DRGGroupingResult:
        return DRGGroupingResult(
            input_data=input_data,
            assigned_group=DRGGroup(code='UNGROUPED', name='未匹配分组', mdc_code='', mdc_name='未分类', weight=0.0, average_cost=0.0),
            alternative_groups=[],
            mdc_category='未分类',
            grouping_reason='未找到匹配的 DRG 分组规则',
            confidence=0.0
        )