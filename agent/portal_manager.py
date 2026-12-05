"""Portal manager — register, list, test job portals."""

from pathlib import Path
from rich.console import Console
from rich.prompt import Prompt
from rich.table import Table

from agent.job_portal_base import load_portals, register_portal_config

console = Console()


def run_portal_manager():
    """Interactive portal management."""
    console.print("\n[bold cyan]🔌 岗位渠道管理[/bold cyan]\n")

    portals = load_portals()
    table = Table(title="已注册渠道")
    table.add_column("名称", style="cyan")
    table.add_column("标签")

    for p in portals:
        table.add_row(p.name, p.label)
    if not portals:
        console.print("[dim]暂无注册渠道[/dim]")
    console.print(table)

    action = Prompt.ask("\n操作", choices=["1", "2", "0"], default="1")
    action_labels = {"1": "注册新渠道", "2": "删除渠道", "0": "返回"}
    console.print(f"[dim]{action_labels[action]}[/dim]")

    if action == "1":
        name = Prompt.ask("渠道名称 (英文 slug)")
        label = Prompt.ask("显示标签")
        console.print("\n[dim]搜索 URL 模板: 用 {keywords} 和 {location} 做占位符[/dim]")
        search_url = Prompt.ask("搜索 URL 模板")
        job_pattern = Prompt.ask("岗位卡片正则 (默认: <div class=\"job\">)", default=r'<div class="job-card">(.*?)</div>')
        console.print("\n[dim]字段提取正则 (从一个岗位卡片 HTML 中提取各字段)[/dim]")
        field_patterns = {}
        for field in ["company", "position", "location", "salary", "url"]:
            pat = Prompt.ask(f"  {field} 正则 (回车跳过)", default="")
            if pat:
                field_patterns[field] = pat
        register_portal_config(name, label, search_url, job_pattern, field_patterns)
        console.print(f"[green]✅ 渠道 {name} 已注册[/green]")

    elif action == "2":
        name = Prompt.ask("要删除的渠道名称")
        portal_file = Path(__file__).resolve().parent.parent / "portals" / f"{name}.json"
        if portal_file.exists():
            portal_file.unlink()
            console.print(f"[green]✅ {name} 已删除[/green]")
        else:
            console.print(f"[red]渠道 {name} 不存在[/red]")
