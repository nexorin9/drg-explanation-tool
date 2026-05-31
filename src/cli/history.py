"""CLI 查询历史记录"""
import json
import click
from pathlib import Path
from datetime import datetime

HISTORY_FILE = Path.home() / '.drg_explainer_history.json'


def save_history(entry: dict):
    history = load_history()
    history.append(entry)
    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
        json.dump(history, f, ensure_ascii=False, indent=2)


def load_history() -> list:
    if not HISTORY_FILE.exists():
        return []
    with open(HISTORY_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)


@click.command(name='history')
@click.option('--limit', '-n', default=10, help='显示最近 N 条记录')
def history_cmd(limit: int):
    """查看历史查询记录"""
    history = load_history()
    if not history:
        click.echo('暂无历史记录')
        return
    for i, entry in enumerate(history[-limit:], 1):
        click.echo(f"{i}. {entry.get('date', '')} | {entry.get('diagnosis', '')} -> {entry.get('drg_code', 'N/A')}")


def add_history(diagnosis: str, drg_code: str):
    save_history({
        'date': datetime.now().isoformat(),
        'diagnosis': diagnosis,
        'drg_code': drg_code
    })