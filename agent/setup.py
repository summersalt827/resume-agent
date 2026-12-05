"""Guided onboarding wizard — import CV, LinkedIn export, diplomas, references into documents/."""

import shutil
from pathlib import Path

from rich.console import Console
from rich.prompt import Prompt, Confirm

from profile import load_all_profiles

console = Console()

DOCUMENTS_DIR = Path(__file__).resolve().parent.parent / "documents"

FOLDER_STRUCTURE = {
    "cv": "主 CV (PDF 或 LaTeX)",
    "linkedin": "LinkedIn 个人资料导出 (PDF)",
    "diplomas": "学位证书和成绩单",
    "references": "推荐信",
    "applications": "历史投递记录 (<公司>_<岗位>/ 子目录)",
}


def _ensure_folders():
    """Create documents folder structure with READMEs."""
    DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)
    for folder, desc in FOLDER_STRUCTURE.items():
        folder_path = DOCUMENTS_DIR / folder
        folder_path.mkdir(exist_ok=True)
        readme = folder_path / "README.md"
        if not readme.exists():
            readme.write_text(f"# {folder}/\n\n{desc}\n\n将相关文件放入此目录。\n", encoding="utf-8")


def _import_file(folder: str, label: str, extensions: tuple[str, ...]) -> str | None:
    """Prompt user to import a file into a documents subfolder."""
    target_dir = DOCUMENTS_DIR / folder
    path = Prompt.ask(f"{label} 文件路径 (回车跳过)", default="")
    if not path:
        return None
    src = Path(path).expanduser().resolve()
    if not src.exists():
        console.print(f"[red]文件不存在: {src}[/red]")
        return None
    if src.suffix.lower() not in extensions:
        console.print(f"[yellow]文件类型 {src.suffix} 不在预期范围内 ({extensions})，仍会复制[/yellow]")
    dst = target_dir / src.name
    shutil.copy2(src, dst)
    console.print(f"[green]已导入: {dst}[/green]")
    return str(dst)


def _validate_profiles():
    """Check profile files completeness."""
    profiles = load_all_profiles()
    required = ["01-candidate-profile", "02-behavioral-profile", "03-writing-style"]
    missing = [r for r in required if r not in profiles]
    if missing:
        console.print(f"[yellow]⚠️  候选人画像不完整，缺少: {missing}[/yellow]")
        console.print("[dim]请确保 profile/ 目录下存在完整的画像文件[/dim]")
    else:
        console.print("[green]✅ 候选人画像完整[/green]")

    # Check for STAR stories
    star = [k for k in profiles if "star" in k.lower() or "04" in k]
    if star:
        console.print(f"[green]✅ STAR 故事库: {star[0]}[/green]")
    else:
        console.print("[yellow]⚠️  缺少 STAR 故事库 (profile/04-star-stories.md)[/yellow]")


def run_setup():
    """Guided onboarding wizard."""
    console.print("\n[bold cyan]🚀 Setup — 求职材料初始化[/bold cyan]\n")
    console.print("[dim]这将引导你一次性导入所有求职材料，后续模块自动引用。[/dim]\n")

    # Step 1: Ensure folders
    _ensure_folders()
    console.print(f"[green]✅ 文档目录已创建: {DOCUMENTS_DIR}[/green]")

    # Step 2: Validate profiles
    _validate_profiles()

    # Step 3: Import documents
    console.print("\n[bold]Step 1: 导入核心材料[/bold]\n")
    _import_file("cv", "主 CV", (".pdf", ".tex", ".md"))
    _import_file("linkedin", "LinkedIn 导出", (".pdf",))

    console.print("\n[bold]Step 2: 学历 & 证书[/bold]\n")
    while Prompt.ask("导入学位/证书?", choices=["y", "n"], default="y") == "y":
        imported = _import_file("diplomas", "学位/证书", (".pdf", ".jpg", ".png"))
        if not imported:
            break

    console.print("\n[bold]Step 3: 推荐信[/bold]\n")
    if Prompt.ask("有推荐信?", choices=["y", "n"], default="n") == "y":
        while Prompt.ask("导入推荐信?", choices=["y", "n"], default="y") == "y":
            imported = _import_file("references", "推荐信", (".pdf", ".md", ".txt"))
            if not imported:
                break

    # Step 4: Summary
    console.print("\n[bold]📋 Setup 完成[/bold]")
    console.print(f"  文档目录: {DOCUMENTS_DIR}")
    for folder in FOLDER_STRUCTURE:
        files = list((DOCUMENTS_DIR / folder).glob("*"))
        docs = [f.name for f in files if f.name != "README.md"]
        status = f"[green]{len(docs)} 个文件[/green]" if docs else "[dim]空[/dim]"
        console.print(f"  {folder}/ — {status}")
