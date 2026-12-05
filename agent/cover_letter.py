"""Cover letter generation — MD → HTML → PDF."""

import os
import tempfile
import subprocess
from pathlib import Path

from rich.console import Console
from rich.prompt import Prompt
import markdown

from agent.client import stream_claude, call_claude
from prompts.system_prompts import COVER_LETTER_SYSTEM
from profile import get_profile_context
from utils.resume_parser import extract_text_from_file

console = Console()

RESUME_DIR = Path(__file__).resolve().parent.parent / "简历"
CHROME_PATH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def _pick_resume() -> str | None:
    """Let user pick a base resume version or provide a customized one."""
    versions = {}
    if RESUME_DIR.exists():
        for entry in sorted(RESUME_DIR.iterdir()):
            if not entry.is_dir() or entry.name.startswith('.'):
                continue
            files = [f for f in entry.iterdir() if f.suffix.lower() in ('.md', '.pdf')]
            if files:
                versions[entry.name] = str(files[0])
    if versions:
        console.print("\n[bold]可用简历版本：[/bold]")
        for i, (name, path) in enumerate(versions.items(), 1):
            console.print(f"  {i}. {name}")
        console.print(f"  0. 手动粘贴简历路径")
        choice = Prompt.ask("选择简历版本", default="1")
        if choice.isdigit():
            idx = int(choice)
            if 1 <= idx <= len(versions):
                return list(versions.values())[idx - 1]
    return Prompt.ask("简历文件路径")


def _generate_cover_letter_md(jd_text: str, resume_text: str, company: str, role: str) -> str:
    """Generate cover letter in markdown via Claude."""
    profile = get_profile_context()
    prompt = f"""Write a professional cover letter for the following job.

## Candidate Profile
{profile}

## Resume
{resume_text}

## Job Description
{jd_text}

## Requirements
- Company: {company}
- Role: {role}
- Follow the writing style rules from the candidate profile
- 250-350 words
- Opening: specific insight about the company
- Body: 2-3 STAR stories mapped to JD
- Close: clear call to action
- Output as clean markdown, no code fences"""
    return call_claude([{"role": "user", "content": prompt}], system=COVER_LETTER_SYSTEM, max_tokens=4096)


def _md_to_pdf(md_content: str, output_pdf: str) -> None:
    """Convert markdown cover letter to styled PDF via Chrome headless."""
    html_body = markdown.markdown(md_content, extensions=['extra', 'sane_lists'])
    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500&display=swap');
  body {{
    font-family: 'Inter', 'PingFang SC', -apple-system, sans-serif;
    font-size: 11.5px; line-height: 1.6; color: #1a1a1a;
    max-width: 680px; margin: 0 auto; padding: 40px 44px;
  }}
  h1 {{ font-size: 14px; font-weight: 600; margin-bottom: 6px; }}
  p {{ margin: 4px 0 8px 0; }}
  ul {{ margin: 2px 0 6px 0; padding-left: 18px; }}
  li {{ margin-bottom: 1px; }}
  hr {{ border: none; border-top: 1px solid #ddd; margin: 16px 0; }}
</style>
</head>
<body>{html_body}</body>
</html>"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False, encoding='utf-8') as f:
        f.write(html_doc)
        html_path = f.name
    try:
        subprocess.run(
            [CHROME_PATH, "--headless", "--disable-gpu", f"--print-to-pdf={output_pdf}", f"file://{html_path}"],
            capture_output=True, timeout=30,
        )
    finally:
        os.unlink(html_path)


def run_cover_letter():
    """Interactive cover letter generation."""
    console.print("\n[bold cyan]📝 Cover Letter 生成[/bold cyan]\n")

    company = Prompt.ask("公司名称")
    role = Prompt.ask("岗位名称")

    resume_path = _pick_resume()
    if not resume_path:
        console.print("[red]需要选择一份简历作为基础[/red]")
        return
    resume_text = extract_text_from_file(resume_path)

    console.print("\n[dim]请粘贴 JD，两次 Enter 确认：[/dim]")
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

    console.print("\n[dim]正在生成 Cover Letter...[/dim]")
    md_content = _generate_cover_letter_md(jd_text, resume_text, company, role)

    # Save MD
    output_dir = Path(__file__).resolve().parent.parent / "投递岗位&定制化简历" / company
    output_dir.mkdir(parents=True, exist_ok=True)
    md_path = output_dir / f"Cover Letter - {role}.md"
    md_path.write_text(md_content, encoding="utf-8")
    console.print(f"\n[green]MD 已保存: {md_path}[/green]")

    console.print("\n" + "─" * 60)
    console.print(md_content)
    console.print("─" * 60)

    if Prompt.ask("\n生成 PDF?", choices=["y", "n"], default="y") == "y":
        pdf_path = output_dir / f"Cover Letter - {role}.pdf"
        _md_to_pdf(md_content, str(pdf_path))
        console.print(f"[green]PDF 已生成: {pdf_path}[/green]")
