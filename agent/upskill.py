"""Skill gap analysis — compare JD requirements against candidate profile, generate learning roadmap."""

from pathlib import Path

from rich.console import Console
from rich.prompt import Prompt
from rich.table import Table

from agent.client import stream_claude, call_claude
from prompts.system_prompts import UPSKILL_SYSTEM
from profile import get_profile_context
from utils.resume_parser import extract_text_from_file

console = Console()

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "upskill"


def run_upskill():
    """Analyze JD vs candidate profile, output skill gaps and learning plan."""
    console.print("\n[bold cyan]📈 技能缺口分析 (Upskill)[/bold cyan]\n")

    console.print("[dim]请粘贴目标 JD，两次 Enter 确认：[/dim]")
    jd_lines: list[str] = []
    empty = 0
    while empty < 2:
        line = input()
        if line == "":
            empty += 1
        else:
            empty = 0
        jd_lines.append(line)
    jd_text = "\n".join(jd_lines).strip()
    if not jd_text:
        console.print("[red]JD 不能为空[/red]")
        return

    profile = get_profile_context()

    # Optionally include a resume
    include_resume = Prompt.ask("是否附带一份简历? (更准确)", choices=["y", "n"], default="y")
    resume_text = ""
    if include_resume == "y":
        resume_path = Prompt.ask("简历路径 (直接回车跳过)", default="")
        if resume_path:
            resume_text = extract_text_from_file(resume_path)

    prompt = f"""Analyze the following JD against my candidate profile and identify skill gaps.

## Candidate Profile
{profile}

## Resume
{resume_text if resume_text else "(not provided — use profile only)"}

## Job Description
{jd_text}

## Output Requirements
1. **Skill Gap Table** — List each required/preferred skill, my level (✅ have / ⚠️ partial / ❌ missing), and gap severity (critical/important/nice-to-have)
2. **Gap Analysis** — For each ❌ or ⚠️ skill: what the skill means in this role's context, how far I am from it, whether it can be bridged
3. **Learning Roadmap** — Prioritized 90-day plan with specific resources (courses, projects, tools) to close the most impactful gaps
4. **Honest Assessment** — Whether this role is realistically achievable within 3 months vs. 6+ months vs. not at current trajectory"""

    console.print("\n[dim]正在分析...[/dim]")
    result = call_claude([{"role": "user", "content": prompt}], system=UPSKILL_SYSTEM, max_tokens=4096)

    console.print("\n" + "─" * 60)
    console.print(result)
    console.print("─" * 60)

    if Prompt.ask("\n保存分析报告?", choices=["y", "n"], default="y") == "y":
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        from datetime import datetime
        ts = datetime.now().strftime("%Y%m%d-%H%M")
        report_path = OUTPUT_DIR / f"upskill-{ts}.md"
        report_path.write_text(result, encoding="utf-8")
        console.print(f"[green]报告已保存: {report_path}[/green]")
