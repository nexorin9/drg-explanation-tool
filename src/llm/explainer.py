"""LLM 解释生成器"""
import os
from typing import Optional
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()


class LLMExplainer:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        self.client = Anthropic(api_key=self.api_key) if self.api_key else None
        self.model = 'claude-sonnet-4-20250514'

    def generate_explanation(self, grouping_result, language: str = 'zh-CN') -> str:
        """生成 DRG 分组解释"""
        if not self.client:
            return self._fallback_explanation(grouping_result)
        try:
            prompt = self._build_explanation_prompt(grouping_result, language)
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                messages=[{'role': 'user', 'content': prompt}]
            )
            return response.content[0].text
        except Exception:
            return self._fallback_explanation(grouping_result)

    def generate_comparison_card(self, grouping_result, language: str = 'zh-CN') -> str:
        """生成备选组对比卡片"""
        if not self.client:
            return self._fallback_comparison(grouping_result)
        try:
            prompt = self._build_comparison_prompt(grouping_result, language)
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                messages=[{'role': 'user', 'content': prompt}]
            )
            return response.content[0].text
        except Exception:
            return self._fallback_comparison(grouping_result)

    def _build_explanation_prompt(self, grouping_result, language: str) -> str:
        main = grouping_result.assigned_group
        diag = grouping_result.input_data.primary_diagnosis
        procs = grouping_result.input_data.procedures or []
        proc_str = '、'.join([f"{p.code}{p.name}" for p in procs]) if procs else '无'
        return f"""您是一位熟悉中国DRG分组规则的医疗保险专家。请对以下DRG分组结果给出清晰的解释，帮助临床医生理解分组逻辑并主动优化临床路径。

## DRG 分组结果
- **分组代码**：{main.code}
- **分组名称**：{main.name}
- **MDC分类**：{main.mdc_name}
- **相对权重**：{main.weight}
- **预估平均费用**：{main.average_cost:.0f}元

## 临床信息
- **主诊断**：{diag.code} {diag.name}
- **手术操作**：{proc_str}
- **分组理由**：{grouping_result.grouping_reason}

## 要求
1. 解释「为什么进这个组」
2. 说明该分组对科室的绩效影响
3. 给出优化建议（在不改变诊疗质量的前提下）
4. **禁止**：提供具体诊断建议、推荐具体药物或手术方案
5. 使用中文，语言简洁专业
"""

    def _build_comparison_prompt(self, grouping_result, language: str) -> str:
        main = grouping_result.assigned_group
        alts = grouping_result.alternative_groups
        if not alts:
            return '无备选分组'
        alt_lines = '\n'.join([f"- **{a.code} {a.name}**：权重{a.weight}，预估费用{a.average_cost:.0f}元" for a in alts])
        return f"""您是一位熟悉中国DRG分组规则的医疗保险专家。请对比备选 DRG 分组。

## 当前分组
- **{main.code} {main.name}**：权重{main.weight}，预估费用{main.average_cost:.0f}元

## 备选分组
{alt_lines}


## 要求
1. 列出每个备选组与当前分组的主要差异
2. 分析对 CMI 和绩效的影响
3. **禁止**：提供具体诊断建议
"""

    def _fallback_explanation(self, grouping_result) -> str:
        main = grouping_result.assigned_group
        diag = grouping_result.input_data.primary_diagnosis
        procs = grouping_result.input_data.procedures or []
        proc_str = '、'.join([f"{p.code}{p.name}" for p in procs]) if procs else '无'
        return (
            f'根据主诊断「{diag.code} {diag.name}」'
            + (f'和手术操作「{proc_str}」' if proc_str != '无' else '')
            + f'，系统分组至 DRG {main.code}（{main.name}），'
            f'MDC分类为「{main.mdc_name}」，相对权重 {main.weight}，预估平均费用 {main.average_cost:.0f}元。'
            f'分组理由：{grouping_result.grouping_reason}。'
            f'提示：配置 ANTHROPIC_API_KEY 可获得更详细的 LLM 解释。'
        )

    def _fallback_comparison(self, grouping_result) -> str:
        main = grouping_result.assigned_group
        alts = grouping_result.alternative_groups
        if not alts:
            return '无备选分组信息。提示：配置 ANTHROPIC_API_KEY 可获得详细对比。'
        lines = [f'**备选组对比**（当前分组 {main.code}，权重{main.weight}）：']
        for a in alts:
            diff = a.weight - main.weight
            lines.append(f'- {a.code} {a.name}：权重差异 {diff:+.2f}，预估费用差异 {a.average_cost - main.average_cost:+.0f}元')
        lines.append('提示：配置 ANTHROPIC_API_KEY 可获得详细的 LLM 对比分析。')
        return '\n'.join(lines)