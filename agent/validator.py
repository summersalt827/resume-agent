"""Fact-check a generated resume against its source resume (and JD). Local, no LLM.

Every hard fact in the output (numbers, dates, company names, emails, phones)
must exist in the source resume or the JD. Anything else is flagged as
unverifiable — AI-generated resumes must never invent facts.
"""

import re
from dataclasses import dataclass, field

from rich.console import Console
from rich.table import Table

console = Console()

NUMBER_RE = re.compile(r"\d[\d,\.]*(?:%|x|k\b|K\b|[mM]\b|万|亿|个月|人|个|年|人)?")
DATE_RE = re.compile(
    r"(?:19|20)\d{2}\s*[-/\.年]\s*\d{1,2}"
    r"|\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+(?:19|20)\d{2}"
    r"|\b(?:19|20)\d{2}\b"
    r"|\b\d{1,2}[-/]\d{4}\b"
)
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE_RE = re.compile(r"(?:\+\d{1,3}[\s-]?)?\d{3,4}[\s-]\d{3,4}[\s-]?\d{0,4}")
COMPANY_HEADER_RE = re.compile(r"^#{2,4}\s+(.+?)(?:\s*\|\s*.*)?$", re.MULTILINE)


@dataclass
class Finding:
    fact: str
    status: str  # "verified" | "from_jd" | "unverifiable"
    detail: str = ""


@dataclass
class FactReport:
    findings: list[Finding] = field(default_factory=list)

    @property
    def unverifiable(self) -> list[Finding]:
        return [f for f in self.findings if f.status == "unverifiable"]

    @property
    def verified(self) -> int:
        return sum(1 for f in self.findings if f.status == "verified")

    @property
    def from_jd(self) -> int:
        return sum(1 for f in self.findings if f.status == "from_jd")


def _extract(text: str) -> dict[str, set[str]]:
    facts: dict[str, set[str]] = {"number": set(), "date": set(), "email": set(), "phone": set(), "company": set()}
    facts["number"] |= {m.group() for m in NUMBER_RE.finditer(text)}
    facts["date"] |= {m.group() for m in DATE_RE.finditer(text)}
    facts["email"] |= {m.group() for m in EMAIL_RE.finditer(text)}
    facts["phone"] |= {m.group() for m in PHONE_RE.finditer(text)}
    facts["company"] |= {m.group(1).strip() for m in COMPANY_HEADER_RE.finditer(text)}
    return facts


def _verify_category(category: str, generated: set[str], source: set[str], jd: set[str], findings: list[Finding], ignore: set[str] | None):
    ignore = ignore or set()
    for fact in sorted(generated):
        if fact in ignore:
            continue
        if fact in source:
            findings.append(Finding(fact, "verified"))
        elif fact in jd:
            findings.append(Finding(fact, "from_jd", "来自 JD"))
        else:
            findings.append(Finding(fact, "unverifiable", "源简历和 JD 中均未出现"))


def verify_facts(source_text: str, generated_text: str, jd_text: str = "", ignore: set[str] | None = None) -> FactReport:
    """Compare hard facts in generated_text against source_text (and jd_text)."""
    source_facts = _extract(source_text)
    jd_facts = _extract(jd_text) if jd_text else {k: set() for k in source_facts}
    gen_facts = _extract(generated_text)

    findings: list[Finding] = []
    # Company names checked strictly against source only — JD mentions don't
    # make a company a real employer (that would be exactly the fabrication
    # this validator exists to catch).
    for fact in sorted(gen_facts["company"]):
        if fact in source_facts["company"]:
            findings.append(Finding(fact, "verified"))
        else:
            findings.append(Finding(fact, "unverifiable", "源简历中无此公司"))
    for cat in ("number", "date", "email", "phone"):
        _verify_category(cat, gen_facts[cat], source_facts[cat], jd_facts[cat], findings, ignore)
    return FactReport(findings)


def print_report(report: FactReport) -> None:
    table = Table(title="🛡️ 事实核对报告（本地运行，不耗 LLM）")
    table.add_column("事实", style="cyan", no_wrap=True)
    table.add_column("状态", style="bold", width=14)
    table.add_column("说明", style="dim")

    for f in report.findings:
        if f.status == "verified":
            icon, style = "✅ 已核验", "green"
        elif f.status == "from_jd":
            icon, style = "ℹ️ 来自JD", "yellow"
        else:
            icon, style = "⚠️ 未核验", "red"
        table.add_row(f.fact, f"[{style}]{icon}[/{style}]", f.detail)

    console.print(table)
    console.print(
        f"[dim]已核验 {report.verified} · 来自JD {report.from_jd} · "
        f"[{'red' if report.unverifiable else 'green'}]未核验 {len(report.unverifiable)}[/{'red' if report.unverifiable else 'green'}][/dim]"
    )
    if report.unverifiable:
        console.print("[bold red]⚠️ 存在未核验事实：请人工确认每一项都出自真实经历，不要保留编造内容。[/bold red]")


def run_verify() -> None:
    """Interactive entry: verify a generated resume file against its source."""
    from rich.prompt import Prompt
    from utils.resume_parser import extract_text_from_file

    console.print("\n[bold green]🛡️ 简历事实核对[/bold green]\n")
    source_path = Prompt.ask("源简历路径（PDF/TXT/MD）").strip().strip('"')
    gen_path = Prompt.ask("待核对简历路径（PDF/TXT/MD）").strip().strip('"')
    jd_path = Prompt.ask("JD 路径（可选，直接回车跳过）", default="").strip().strip('"')

    try:
        source_text = extract_text_from_file(source_path)
        gen_text = extract_text_from_file(gen_path)
    except Exception as e:
        console.print(f"[red]读取失败: {e}[/red]")
        return

    jd_text = ""
    if jd_path:
        try:
            jd_text = extract_text_from_file(jd_path)
        except Exception as e:
            console.print(f"[yellow]JD 读取失败，跳过: {e}[/yellow]")

    report = verify_facts(source_text, gen_text, jd_text)
    print_report(report)
