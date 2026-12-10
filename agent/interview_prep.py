"""Structured interview prep — STAR library, behavioral framework, company research, mock interviews."""

from datetime import datetime

from rich.console import Console
from rich.prompt import Prompt, Confirm

from agent.client import call_claude, stream_claude
from agent.interview_doc_tracker import (
    record_generation,
    get_milestone,
    mark_milestone_reached,
    collect_all_interview_data,
    INTERVIEW_DIR,
)
from prompts.system_prompts import INTERVIEW_PREP_SYSTEM
from profile import load_profile, get_profile_context

console = Console()

def _run_cross_interview_analysis(milestone: int):
    """Analyze patterns across all accumulated interview docs to inform next prep."""
    console.print(f"\n[bold magenta]📊 跨面试分析 — 已累积 {milestone} 份面试文档[/bold magenta]")
    console.print("[dim]正在分析所有面试记录的打分和结果...[/dim]")

    data = collect_all_interview_data()
    if not data:
        console.print("[dim]无可分析的面试数据[/dim]")
        return

    summary_parts = []
    for company, entries in data.items():
        summary_parts.append(f"\n### {company} ({len(entries)} 份文档)")
        for e in entries:
            summary_parts.append(f"- {e['file']} ({e['size']} chars)")

    summary = "\n".join(summary_parts)

    prompt = f"""你是一位面试教练。请分析以下所有面试记录，提炼出跨面试的洞察，帮助候选人在下一次面试中表现更好。

## 所有面试文档概览
{summary}

## 请分析以下内容

1. **打分趋势** — 哪些类型的问题持续得分较低？共同弱点是什么？
2. **面试结果模式** — 真实面试记录中的反馈有没有共同主题？
3. **技能缺口** — 哪些能力在多场面试中被反复挑战？
4. **STAR 故事效果** — 哪些故事/案例在多个面试中被认可？哪些需要重新打磨？
5. **可操作建议** — 下次面试前最应该重点准备的 3 件事

请用中文输出，控制在 500 字以内。格式简洁，每条建议加粗标题。"""

    analysis = call_claude([{"role": "user", "content": prompt}], max_tokens=2048)

    analysis_path = INTERVIEW_DIR / f"_跨面试洞察-{milestone}份.md"
    analysis_path.write_text(
        f"# 跨面试洞察 — {milestone} 份文档\n\n"
        f"> 生成日期: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
        f"{analysis}",
        encoding="utf-8",
    )
    console.print(f"\n[green]跨面试分析已保存: {analysis_path}[/green]")
    mark_milestone_reached(milestone)


def _research_company(company: str, role: str) -> str:
    """Generate company research brief."""
    profile = get_profile_context()
    star_stories = load_profile("04-star-stories")
    prompt = f"""Research and prepare a briefing for an interview with {company} for the role: {role}.

## Candidate Profile
{profile}

## STAR Stories Available
{star_stories}

## Output
1. **Company Snapshot** — What they do, stage, funding, key products, recent news
2. **Role Deconstruction** — What this role really needs (beyond the JD), key challenges
3. **Match Map** — Which STAR stories align with their likely questions, and why
4. **Questions to Ask** — 5 smart questions that show research depth
5. **Red Flags / Watch Points** — Culture fit risks, compensation norms, known issues

Output in Chinese. Keep under 800 words."""
    return call_claude([{"role": "user", "content": prompt}], system=INTERVIEW_PREP_SYSTEM, max_tokens=4096)


def _generate_mock_questions(company: str, role: str, jd_text: str) -> str:
    """Generate role-specific behavioral + technical questions."""
    profile = get_profile_context()
    star_stories = load_profile("04-star-stories")
    prompt = f"""Generate a mock interview question set for {company} - {role}.

## JD
{jd_text}

## Candidate Profile
{profile}

## Available STAR Stories
{star_stories}

## Requirements
- 3 behavioral questions (mapped to JD requirements)
- 2 technical/domain questions specific to this role
- 1 case/scenario question (what would you do if...)
- For each question: (a) what the interviewer is really testing, (b) which STAR story fits best, (c) a model answer structure
- Flag questions where the candidate has a skill gap

Output in Chinese."""
    return call_claude([{"role": "user", "content": prompt}], system=INTERVIEW_PREP_SYSTEM, max_tokens=4096)


def _run_mock_interview(questions: str, company: str, role: str):
    """Interactive mock interview session."""
    console.print("\n[bold yellow]🎤 模拟面试开始[/bold yellow]")
    console.print("[dim]回答每题后我会评分 (1-10)，低于 7 分需重新回答[/dim]\n")

    # Parse questions from output — simple split by numbered items
    q_lines = [line.strip() for line in questions.split("\n") if line.strip().startswith(("1.", "2.", "3.", "4.", "5.", "6."))]
    if not q_lines:
        console.print("[red]无法解析面试题目，请查看原始输出[/red]")
        console.print(questions)
        return

    results: list[dict] = []
    for q_line in q_lines:
        console.print(f"\n[bold cyan]{q_line}[/bold cyan]")
        answer = Prompt.ask("\n你的回答")

        score_prompt = f"""Rate this interview answer on a 1-10 scale.

Question: {q_line}
Answer: {answer}

Output format:
Score: X/10
Feedback (1-2 sentences in Chinese):
Model answer hint (1 sentence):"""
        feedback = call_claude([{"role": "user", "content": score_prompt}], system=INTERVIEW_PREP_SYSTEM, max_tokens=512)
        console.print(f"\n[dim]{feedback}[/dim]")

        # Extract score
        score = 7
        for line in feedback.split("\n"):
            if "Score:" in line or "分" in line:
                try:
                    score = int("".join(c for c in line if c.isdigit()))
                except ValueError:
                    pass

        if score < 7:
            console.print(f"[red]评分 {score}/10 — 请重新回答[/red]")
            answer2 = Prompt.ask("\n重新回答")
            feedback2 = call_claude(
                [{"role": "user", "content": f"""Re-rate this revised answer.

Question: {q_line}
Original: {answer}
Revised: {answer2}

Output: Score X/10 + 1 sentence feedback in Chinese"""}],
                system=INTERVIEW_PREP_SYSTEM, max_tokens=256,
            )
            console.print(f"\n[dim]{feedback2}[/dim]")

        results.append({"question": q_line, "answer": answer, "feedback": feedback})

    # Save
    ts = datetime.now().strftime("%Y%m%d-%H%M")
    save_dir = INTERVIEW_DIR / company
    save_dir.mkdir(parents=True, exist_ok=True)
    report = f"# {company} — {role} 模拟面试记录\n\n{ts}\n\n"
    for i, r in enumerate(results, 1):
        report += f"## Q{i}\n{r['question']}\n\n**回答:** {r['answer']}\n\n**反馈:** {r['feedback']}\n\n---\n\n"
    report_path = save_dir / f"模拟面试-{ts}.md"
    report_path.write_text(report, encoding="utf-8")
    console.print(f"\n[green]面试记录已保存: {report_path}[/green]")

    rel = str(report_path.relative_to(INTERVIEW_DIR))
    record_generation(rel, "mock_interview")
    _check_milestone()


def _check_milestone():
    """Check if we hit a doc-count milestone and trigger cross-interview analysis."""
    milestone = get_milestone()
    if milestone:
        if Confirm.ask(f"\n[bold magenta]已累积 {milestone} 份面试文档，是否生成跨面试洞察分析？[/bold magenta]", default=True):
            _run_cross_interview_analysis(milestone)


def run_interview_prep():
    """Main interview prep flow."""
    console.print("\n[bold cyan]🎤 面试准备[/bold cyan]\n")

    company = Prompt.ask("公司名称")
    role = Prompt.ask("岗位名称")

    console.print("\n[dim]请粘贴 JD (两次 Enter 确认):[/dim]")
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

    mode = Prompt.ask(
        "\n选择模式",
        choices=["1", "2", "3"],
        default="1",
    )
    mode_label = {"1": "公司研究 + 出题 + 模拟", "2": "仅出题", "3": "仅公司研究"}
    console.print(f"[dim]{mode_label[mode]}[/dim]")

    if mode in ("1", "3"):
        console.print("\n[dim]正在研究公司...[/dim]")
        research = _research_company(company, role)
        console.print("\n" + "─" * 60)
        console.print(research)
        console.print("─" * 60)
        research_path = INTERVIEW_DIR / company / f"{company}-研究简报-{datetime.now().strftime('%Y%m%d')}.md"
        research_path.parent.mkdir(parents=True, exist_ok=True)
        research_path.write_text(research, encoding="utf-8")
        console.print(f"[green]研究简报已保存: {research_path}[/green]")

        rel = str(research_path.relative_to(INTERVIEW_DIR))
        record_generation(rel, "research_brief")
        _check_milestone()

    if mode in ("1", "2"):
        console.print("\n[dim]正在生成面试题...[/dim]")
        questions = _generate_mock_questions(company, role, jd_text)
        console.print("\n" + "─" * 60)
        console.print(questions)
        console.print("─" * 60)

        # 面试弹药落盘（货物化：出题不再只留在控制台）
        ammo_dir = INTERVIEW_DIR / company
        ammo_dir.mkdir(parents=True, exist_ok=True)
        ammo_path = ammo_dir / f"{company}-{role}-面试弹药-{datetime.now().strftime('%Y%m%d')}.md"
        ammo_path.write_text(
            f"# {company} — {role} 面试弹药\n\n"
            f"> 生成日期: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
            f"{questions}\n",
            encoding="utf-8",
        )
        console.print(f"[green]面试弹药已保存: {ammo_path}[/green]")

        if mode == "1" and Prompt.ask("\n开始模拟面试?", choices=["y", "n"], default="y") == "y":
            _run_mock_interview(questions, company, role)
