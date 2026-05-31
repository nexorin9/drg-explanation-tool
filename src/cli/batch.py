"""CLI 批量处理命令"""
import click
import json
import yaml
import csv
from pathlib import Path
from src.rules.loader import DRGRuleLoader
from src.rules.grouper import DRGGrouper
from src.llm.explainer import LLMExplainer
from src.icd.codes import ICD10Code, ICD9CM3Code, DRGGrouperInput


@click.command(name='batch')
@click.option('--rules', '-r', required=True, help='DRG 规则文件路径')
@click.option('--input', '-i', 'input_file', required=True, help='批量输入文件（JSON 或 YAML）')
@click.option('--output', '-o', 'output_file', required=True, help='输出 CSV 文件路径')
@click.option('--api-key', '-k', default=None, help='Anthropic API Key')
def batch_cmd(rules: str, input_file: str, output_file: str, api_key: str):
    """批量处理 DRG 分组"""
    loader = DRGRuleLoader(rules)
    grouper = DRGGrouper(loader)
    explainer = LLMExplainer(api_key)

    with open(input_file, 'r', encoding='utf-8') as f:
        if input_file.endswith('.yaml') or input_file.endswith('.yml'):
            data = yaml.safe_load(f)
        else:
            data = json.load(f)

    items = data if isinstance(data, list) else data.get('items', [])

    results = []
    for item in items:
        diag = ICD10Code(code=item['primary_diagnosis'], name=item.get('diagnosis_name', ''), chapter='')
        procs = []
        for pc in item.get('procedures', []):
            proc_info = loader.get_icd9cm3_info(pc)
            procs.append(ICD9CM3Code(code=pc, name=proc_info.get('name', pc) if proc_info else pc, category=''))
        primary_proc = procs[0] if procs else None
        input_data = DRGGrouperInput(primary_diagnosis=diag, secondary_diagnoses=[],
                                     primary_procedure=primary_proc, procedures=procs)
        result = grouper.group(input_data)
        explanation = explainer.generate_explanation(result) if explainer.client else explainer._fallback_explanation(result)
        results.append({
            'primary_diagnosis': diag.code,
            'procedures': ','.join([p.code for p in procs]),
            'drg_code': result.assigned_group.code,
            'drg_name': result.assigned_group.name,
            'mdc': result.assigned_group.mdc_name,
            'weight': result.assigned_group.weight,
            'avg_cost': result.assigned_group.average_cost,
            'confidence': result.confidence,
            'explanation': explanation
        })

    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)

    click.echo(f'批量处理完成，共 {len(results)} 条记录，输出至 {output_file}')