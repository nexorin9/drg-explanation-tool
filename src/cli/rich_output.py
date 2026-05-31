"""CLI Rich 彩色输出"""
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

console = Console()


def print_grouping_result(result):
    """打印分组结果（彩色）"""
    grp = result.assigned_group
    panel = Panel(
        f"[bold]DRG {grp.code}[/bold] {grp.name}\n"
        f"MDC：{grp.mdc_name} | 权重：{grp.weight} | 预估费用：{grp.average_cost:.0f}元",
        title="分组结果",
        border_style="green"
    )
    console.print(panel)


def print_alternatives(result):
    """打印备选组对比（彩色表格）"""
    if not result.alternative_groups:
        return
    table = Table(title="备选组对比")
    table.add_column("DRG", style="cyan")
    table.add_column("名称", style="white")
    table.add_column("权重", justify="right")
    table.add_column("预估费用", justify="right")
    table.add_column("权重差", justify="right")
    current_weight = result.assigned_group.weight
    for alt in result.alternative_groups:
        diff = alt.weight - current_weight
        diff_color = "green" if diff > 0 else "red" if diff < 0 else "white"
        diff_str = f"[{diff_color}]{diff:+.2f}[/{diff_color}]"
        table.add_row(alt.code, alt.name, str(alt.weight), f"{alt.average_cost:.0f}元", diff_str)
    console.print(table)


def print_explanation(explanation: str):
    """打印 LLM 解释（彩色面板）"""
    console.print(Panel(explanation, title="LLM 解释", border_style="blue"))