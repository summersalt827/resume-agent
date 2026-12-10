"""ATS keyword hit table — local, no LLM calls.

JD 关键词提取（词频 + 专有名词/大写词加权）→ 简历命中检查 → 命中表报告。
输出「匹配点说明」的表格化升级版：每行一个 JD 关键词，标出简历是否命中、
出现次数与首次出现位置，末尾给覆盖率 + 未命中清单。
"""
from __future__ import annotations

import re
from collections import Counter
from datetime import datetime
from pathlib import Path

from rich.console import Console
from rich.prompt import Prompt

from utils.resume_parser import extract_text_from_file
from agent.matcher import scan_resume_versions

console = Console()

RESUME_DIR = Path(__file__).resolve().parent.parent / "简历"
OUT_DIR = Path(__file__).resolve().parent.parent / "投递岗位&定制化简历" / "_ATS命中表"

STOPWORDS = {
    "the", "and", "for", "with", "you", "our", "your", "will", "are", "have",
    "has", "not", "that", "this", "from", "they", "them", "their", "about",
    "into", "more", "most", "other", "some", "such", "than", "then", "these",
    "what", "when", "where", "which", "while", "who", "why", "can", "could",
    "should", "would", "must", "may", "might", "shall", "new", "all", "any",
    "each", "few", "own", "same", "very", "just", "also", "via", "per", "etc",
    "including", "within", "across", "between", "through", "during", "over",
    "under", "again", "once", "both", "either", "neither", "every", "most",
    "first", "last", "next", "many", "much", "need", "want", "use", "make",
    "work", "job", "role", "team", "year", "years", "experience", "ability",
    "strong", "plus", "bonus", "nice", "preferred", "required", "skills",
    "responsibilities", "qualifications", "benefits", "salary", "location",
    "remote", "hybrid", "office", "full", "time", "part", "apply", "candidate",
    "candidates", "position", "company", "we're", "weve", "youre", "you'll",
    "dont", "doesnt", "isnt", "its", "it's", "we", "us", "be", "is", "are",
    "was", "were", "been", "being", "do", "does", "did", "doing", "get",
}


def extract_keywords(jd_text: str, top_n: int = 30) -> list[tuple[str, int]]:
    """Extract weighted JD keywords. Uppercase/camel terms (skill-like) get +2."""
    words = re.findall(r"[A-Za-z][A-Za-z\-\+#.]{2,}", jd_text)
    weighted: dict[str, int] = {}
    for w in words:
        k = w.lower()
        if k in STOPWORDS:
            continue
        boost = 2 if (w.isupper() or (w[0].isupper() and w != w.capitalize())) else 0
        weighted[k] = weighted.get(k, 0) + 1 + boost
    return sorted(weighted.items(), key=lambda kv: -kv[1])[:top_n]


def hit_table(jd_text: str, resume_text: str):
    """Return (rows, hits) — rows: (keyword, weight, count, first_line)."""
    kws = extract_keywords(jd_text)
    rl = resume_text.lower()
    rows: list[tuple[str, int, int, str]] = []
    for kw, w in kws:
        n = rl.count(kw)
        loc = ""
        if n:
            for line in resume_text.splitlines():
                if kw in line.lower():
                    loc = line.strip()[:70]
                    break
        rows.append((kw, w, n, loc))
    hits = sum(1 for r in rows if r[2] > 0)
    return rows, hits


def render_md(rows, hits, resume_name: str, jd_text: str) -> str:
    total = len(rows)
    cov = round(hits / total * 100) if total else 0
    missing = [kw for kw, _, n, _ in rows if n == 0]
    lines = [
        "# ATS 词频命中表",
        "",
        f"> 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M')} · 简历: {resume_name}",
        f"> 覆盖率: **{hits}/{total} ({cov}%)**",
        "",
        "| # | JD 关键词 | JD 权重 | 简历命中 | 次数 | 首次出现位置 |",
        "|---|---|---|---|---|---|",
    ]
    for i, (kw, w, n, loc) in enumerate(rows, 1):
        mark = "✅" if n else "❌"
        lines.append(f"| {i} | {kw} | {w} | {mark} | {n} | {loc or '—'} |")
    lines += [
        "",
        f"## 未命中清单（{len(missing)} 个）— 定制简历时优先补这些词",
        "",
        ", ".join(f"`{m}`" for m in missing) if missing else "全部命中 🎉",
        "",
        "> 用法：每个 ❌ 关键词 = 简历与 JD 之间的一个「词差」。",
        "> 定制时把真实经历翻译成这些词，不是凭空添加。",
    ]
    return "\n".join(lines)


def run_ats_check() -> None:
    console.print("\n[bold cyan]🎯 ATS 词频命中检查[/bold cyan]\n")

    versions = scan_resume_versions()
    if not versions:
        console.print("[yellow]未找到简历版本，请先在 简历/ 目录下添加。[/yellow]")
        return
    names = list(versions.keys())
    for i, name in enumerate(names, 1):
        console.print(f"  [bold]{i}[/bold]  {name}")
    choice = Prompt.ask("选择要检查的简历版本", choices=[str(i + 1) for i in range(len(names))], default="1")
    resume_path = versions[names[int(choice) - 1]]
    resume_name = names[int(choice) - 1]
    resume_text = extract_text_from_file(resume_path)

    console.print("\n[dim]请粘贴目标 JD，两次 Enter 确认：[/dim]")
    lines: list[str] = []
    empty = 0
    while empty < 2:
        line = input()
        if line == "":
            empty += 1
        else:
            empty = 0
            lines.append(line)
    jd_text = "\n".join(lines).strip()
    if not jd_text:
        console.print("[yellow]JD 为空，已取消。[/yellow]")
        return

    rows, hits = hit_table(jd_text, resume_text)
    md = render_md(rows, hits, resume_name, jd_text)

    console.print()
    for i, (kw, w, n, _loc) in enumerate(rows, 1):
        mark = "[green]✓[/green]" if n else "[red]✗[/red]"
        console.print(f"  {mark} {kw} (JD×{w}, 简历×{n})")
    console.print(f"\n[bold]覆盖率: {hits}/{len(rows)}[/bold]\n")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / f"ATS命中表-{resume_name}-{datetime.now().strftime('%Y%m%d-%H%M')}.md"
    out.write_text(md, encoding="utf-8")
    console.print(f"[green]命中表已保存: {out}[/green]")


if __name__ == "__main__":
    run_ats_check()
