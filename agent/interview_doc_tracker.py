"""Track interview document generation and detect new docs between runs."""

import json
from pathlib import Path
from datetime import datetime
from typing import Optional

from rich.console import Console
from rich.prompt import Confirm

console = Console()

INTERVIEW_DIR = Path(__file__).resolve().parent.parent / "面试"
STATE_FILE = Path(__file__).resolve().parent.parent / "data" / "interview_docs_state.json"


def load_state() -> dict:
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    return {
        "last_known_files": {},
        "total_generated": 0,
        "last_main_run": None,
        "generation_log": [],
        "milestones_reached": [],
    }


def save_state(state: dict):
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")


def scan_interview_docs() -> dict[str, str]:
    """Scan all files in 面试/ dir, return {rel_path: mtime_iso}."""
    files = {}
    if not INTERVIEW_DIR.exists():
        return files
    for f in INTERVIEW_DIR.rglob("*"):
        if f.is_file() and not f.name.startswith(".") and not f.name.endswith(".pdf") and not f.name.endswith(".html"):
            rel = str(f.relative_to(INTERVIEW_DIR))
            files[rel] = datetime.fromtimestamp(f.stat().st_mtime).isoformat()
    return files


def check_for_new_docs() -> tuple[list[str], dict]:
    """Return (new_files_since_last_main_run, current_state)."""
    state = load_state()
    current = scan_interview_docs()
    last_known = state.get("last_known_files", {})
    new_files = [f for f in current if f not in last_known]
    return new_files, state


def mark_docs_seen():
    """Update known files to current state, record this main.py run."""
    state = load_state()
    state["last_known_files"] = scan_interview_docs()
    state["last_main_run"] = datetime.now().isoformat()
    save_state(state)


def get_doc_count() -> int:
    """Total number of non-JD, non-DS_Store content docs in 面试/."""
    state = load_state()
    return len([f for f in state.get("last_known_files", {})
                if not f.endswith("JD.md") and not f.endswith("JD.txt")])


def get_total_generated() -> int:
    return load_state().get("total_generated", 0)


def record_generation(file_rel: str, doc_type: str):
    """Record that an interview document was just generated."""
    state = load_state()
    state["last_known_files"] = scan_interview_docs()
    state["total_generated"] = state.get("total_generated", 0) + 1
    state["generation_log"].append({
        "file": file_rel,
        "time": datetime.now().isoformat(),
        "type": doc_type,
    })
    # Keep only last 50 log entries
    if len(state["generation_log"]) > 50:
        state["generation_log"] = state["generation_log"][-50:]
    save_state(state)


def get_milestone() -> Optional[int]:
    """Return milestone number if total_generated just hit one, else None."""
    total = load_state().get("total_generated", 0)
    reached = set(load_state().get("milestones_reached", []))
    milestone = (total // 10) * 10
    if milestone > 0 and milestone not in reached:
        return milestone
    return None


def mark_milestone_reached(milestone: int):
    state = load_state()
    reached = state.get("milestones_reached", [])
    if milestone not in reached:
        reached.append(milestone)
        state["milestones_reached"] = reached
        save_state(state)


def collect_all_interview_data() -> dict[str, list[dict]]:
    """Collect all mock interview scores and real interview records."""
    companies = {}
    if not INTERVIEW_DIR.exists():
        return companies

    for company_dir in sorted(INTERVIEW_DIR.iterdir()):
        if not company_dir.is_dir():
            continue
        entries = []
        for f in sorted(company_dir.iterdir(), key=lambda x: x.name):
            if f.is_file() and f.suffix == ".md" and not f.name.startswith("."):
                try:
                    text = f.read_text(encoding="utf-8")
                    entries.append({
                        "file": f.name,
                        "content": text[:3000],  # first 3000 chars for analysis
                        "size": len(text),
                    })
                except Exception:
                    pass
        if entries:
            companies[company_dir.name] = entries
    return companies


def prompt_cleanup_interview_docs():
    """Ask user whether to clean up interview document directories."""
    if not INTERVIEW_DIR.exists():
        return

    dirs = sorted([d for d in INTERVIEW_DIR.iterdir() if d.is_dir()])
    if not dirs:
        return

    from rich.prompt import Prompt

    console.print("\n[yellow]🗑️  面试文档清理[/yellow]")
    console.print("[dim]以下是所有面试公司目录:[/dim]\n")
    for i, d in enumerate(dirs, 1):
        file_count = len([f for f in d.rglob("*") if f.is_file() and not f.name.startswith(".")])
        console.print(f"  {i}. {d.name} ({file_count} 个文件)")

    console.print("\n[dim]输入要删除的目录编号（逗号分隔），或按 Enter 跳过:[/dim]")
    choice = Prompt.ask("选择", default="")

    if not choice.strip():
        console.print("[dim]跳过清理[/dim]")
        return

    try:
        indices = [int(x.strip()) - 1 for x in choice.split(",") if x.strip().isdigit()]
    except ValueError:
        console.print("[dim]无效输入，跳过[/dim]")
        return

    import shutil
    for idx in indices:
        if 0 <= idx < len(dirs):
            d = dirs[idx]
            shutil.rmtree(d)
            console.print(f"[green]已删除: {d.name}[/green]")

    mark_docs_seen()
