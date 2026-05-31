"""CLI 主入口"""
import click
import json
from pathlib import Path
from src.rules.loader import DRGRuleLoader
from src.rules.grouper import DRGGrouper
from src.llm.explainer import LLMExplainer
from src.icd.codes import ICD10Code, ICD9CM3Code, DRGGrouperInput
from src.cli.batch import batch_cmd
from src.cli.history import history_cmd, add_history


def get_project_root() -> Path:
    return Path(__file__).parent.parent.parent


@click.group()
def main():
    """DRG 分组结果可解释性工具"""
    pass


@main.command()
@click.option('--rules', '-r', default=str(get_project_root() / 'data' / 'drg_rules_sample.yaml'),
              help='DRG 规则文件路径')
@click.option('--api-key', '-k', default=None, help='Anthropic API Key')
@click.option('--output', '-o', default=None, help='结果输出 JSON 文件路径')
def explain(rules: str, api_key: str, output: str):
    """交互式 DRG 分组解释"""
    loader = DRGRuleLoader(rules)
    grouper = DRGGrouper(loader)
    explainer = LLMExplainer(api_key=api_key)

    click.echo('=== DRG 分组结果可解释性工具 ===')
    click.echo('（输入 q 退出）\n')

    while True:
        diag_code = click.prompt('请输入主诊断 ICD-10 编码（如 E11.9）', default='')
        if diag_code.lower() == 'q':
            break

        diag_info = loader.get_icd10_info(diag_code)
        if not diag_info:
            click.secho(f'警告：未找到诊断码 {diag_code}，将尝试模糊匹配', fg='yellow')
            diag_name = diag_code
        else:
            diag_name = diag_info.get('name', diag_code)

        primary_diag = ICD10Code(code=diag_code, name=diag_name, chapter='')

        # 可选：输入手术代码
        proc_code = click.prompt('请输入主手术 ICD-9-CM-3 编码（如 47.01，留空则无手术）', default='')
        if proc_code:
            proc_info = loader.get_icd9cm3_info(proc_code)
            if not proc_info:
                click.secho(f'警告：未找到手术码 {proc_code}', fg='yellow')
                proc_name = proc_code
            else:
                proc_name = proc_info.get('name', proc_code)
            primary_proc = ICD9CM3Code(code=proc_code, name=proc_name, category='')
        else:
            primary_proc = None

        input_data = DRGGrouperInput(primary_diagnosis=primary_diag, secondary_diagnoses=[],
                                     primary_procedure=primary_proc)

        result = grouper.group(input_data)

        click.echo(f'\n--- 分组结果 ---')
        grp = result.assigned_group
        click.echo(f'DRG 代码：{grp.code}')
        click.echo(f'DRG 名称：{grp.name}')
        click.echo(f'MDC 分类：{grp.mdc_name}')
        click.echo(f'相对权重：{grp.weight}')
        click.echo(f'预估平均费用：{grp.average_cost:.0f}元')
        click.echo(f'置信度：{result.confidence:.0%}')
        click.echo(f'分组理由：{result.grouping_reason}')

        click.echo(f'\n--- LLM 解释 ---')
        explanation = explainer.generate_explanation(result)
        click.echo(explanation)

        if result.alternative_groups:
            click.echo(f'\n--- 备选组对比 ---')
            comparison = explainer.generate_comparison_card(result)
            click.echo(comparison)

        if output:
            out_data = {
                'primary_diagnosis': primary_diag.code,
                'diagnosis_name': primary_diag.name,
                'primary_procedure': proc_code if proc_code else None,
                'drg_code': grp.code,
                'drg_name': grp.name,
                'mdc': grp.mdc_name,
                'weight': grp.weight,
                'avg_cost': grp.average_cost,
                'confidence': result.confidence,
                'grouping_reason': result.grouping_reason,
                'explanation': explanation,
                'alternatives': [
                    {'code': a.code, 'name': a.name, 'weight': a.weight, 'avg_cost': a.average_cost}
                    for a in result.alternative_groups
                ] if result.alternative_groups else []
            }
            with open(output, 'w', encoding='utf-8') as f:
                json.dump(out_data, f, ensure_ascii=False, indent=2)
            click.echo(f'\n结果已保存至 {output}')

        add_history(f"{primary_diag.code} {primary_diag.name}", grp.code)
        click.echo('\n' + '='*50 + '\n')


main.add_command(batch_cmd)
main.add_command(history_cmd)

if __name__ == '__main__':
    main()