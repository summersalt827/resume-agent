"""Resume template management — register, list, apply templates."""

import json
from pathlib import Path

from rich.console import Console
from rich.prompt import Prompt
from rich.table import Table

console = Console()

TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"
REGISTRY_FILE = TEMPLATES_DIR / "registry.json"


def _load_registry() -> dict:
    if REGISTRY_FILE.exists():
        return json.loads(REGISTRY_FILE.read_text(encoding="utf-8"))
    return {"templates": []}


def _save_registry(registry: dict):
    REGISTRY_FILE.write_text(json.dumps(registry, ensure_ascii=False, indent=2), encoding="utf-8")


def list_templates() -> list[dict]:
    """Return all registered templates."""
    return _load_registry().get("templates", [])


def get_template(name: str) -> dict | None:
    """Get a template by name."""
    for t in list_templates():
        if t["name"] == name:
            return t
    return None


def get_default_template() -> dict | None:
    """Return the default template."""
    for t in list_templates():
        if t.get("default"):
            return t
    templates = list_templates()
    return templates[0] if templates else None


def add_template(name: str, label: str, format: str, path: str, description: str, keywords: list[str]):
    """Register a new template."""
    registry = _load_registry()
    # Remove existing with same name
    registry["templates"] = [t for t in registry["templates"] if t["name"] != name]
    registry["templates"].append({
        "name": name,
        "label": label,
        "format": format,
        "path": path,
        "description": description,
        "keywords": keywords,
        "default": len(registry["templates"]) == 0,
    })
    _save_registry(registry)


def run_template_manager():
    """Interactive template management."""
    console.print("\n[bold cyan]📋 简历模板管理[/bold cyan]\n")

    templates = list_templates()
    table = Table(title="已注册模板")
    table.add_column("名称", style="cyan")
    table.add_column("标签", style="bold")
    table.add_column("格式")
    table.add_column("默认")
    table.add_column("描述", style="dim")

    for t in templates:
        table.add_row(
            t["name"],
            t["label"],
            t["format"],
            "✅" if t.get("default") else "",
            t.get("description", "")[:60],
        )
    console.print(table)

    action = Prompt.ask(
        "\n操作",
        choices=["1", "2", "3", "0"],
        default="1",
    )
    action_labels = {
        "1": "注册新模板",
        "2": "设为首选默认",
        "3": "删除模板",
        "0": "返回",
    }
    console.print(f"[dim]{action_labels[action]}[/dim]")

    if action == "1":
        name = Prompt.ask("模板名称 (英文 slug)")
        label = Prompt.ask("显示标签")
        fmt = Prompt.ask("格式", choices=["markdown", "latex", "html"], default="markdown")
        path = Prompt.ask("模板路径 (相对于 templates/)")
        desc = Prompt.ask("描述")
        kw = Prompt.ask("关键词 (逗号分隔)", default="")
        keywords = [k.strip() for k in kw.split(",") if k.strip()]
        add_template(name, label, fmt, path, desc, keywords)
        console.print(f"[green]✅ 模板 {name} 已注册[/green]")

    elif action == "2":
        name = Prompt.ask("设为默认的模板名称")
        registry = _load_registry()
        for t in registry["templates"]:
            t["default"] = (t["name"] == name)
        _save_registry(registry)
        console.print(f"[green]✅ {name} 已设为默认模板[/green]")

    elif action == "3":
        name = Prompt.ask("要删除的模板名称")
        registry = _load_registry()
        registry["templates"] = [t for t in registry["templates"] if t["name"] != name]
        _save_registry(registry)
        console.print(f"[green]✅ {name} 已删除[/green]")
