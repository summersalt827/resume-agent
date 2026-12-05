"""Salary lookup — benchmark role/location/level against market data."""

import json
from pathlib import Path

from rich.console import Console
from rich.table import Table
from rich.prompt import Prompt

console = Console()

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
BENCHMARKS_FILE = DATA_DIR / "salary_benchmarks.json"


def _load_benchmarks() -> dict:
    if BENCHMARKS_FILE.exists():
        return json.loads(BENCHMARKS_FILE.read_text(encoding="utf-8"))
    return {}


def _get_market_data(role_keyword: str, location: str, level: str) -> list[dict]:
    """Filter benchmarks by role, location, level."""
    data = _load_benchmarks()
    results = []
    entries = data.get("entries", [])
    for entry in entries:
        role_match = role_keyword.lower() in entry.get("role", "").lower()
        loc_match = location.lower() in entry.get("location", "").lower()
        lvl_match = level.lower() in entry.get("level", "").lower() if level else True
        if role_match and loc_match and lvl_match:
            results.append(entry)
    return results


def run_salary_lookup():
    """Interactive salary lookup from benchmarks."""
    console.print("\n[bold cyan]💰 薪资对标[/bold cyan]\n")

    data = _load_benchmarks()
    if not data.get("entries"):
        console.print("[yellow]薪资数据库为空。请先填充 data/salary_benchmarks.json[/yellow]")
        _add_sample_data()
        data = _load_benchmarks()

    entries = data.get("entries", [])

    # Summary by category
    console.print("[bold]按公司类型汇总 (SGD/月, 实习):[/bold]\n")
    table = Table(title="")
    table.add_column("类型", style="cyan")
    table.add_column("公司示例", style="dim")
    table.add_column("区间 (SGD)")
    table.add_column("中位 (SGD)")
    for cat in data.get("categories", []):
        table.add_row(cat["name"], cat["examples"], cat["range"], cat["median"])
    console.print(table)

    # Search
    console.print()
    role = Prompt.ask("岗位关键词 (如 PM, Data, SWE)", default="PM")
    location = Prompt.ask("地区", default="Singapore")
    level = Prompt.ask("级别 (Intern/New Grad/Senior)", default="Intern")

    results = _get_market_data(role, location, level)
    if results:
        console.print(f"\n[bold]匹配 {len(results)} 条:[/bold]\n")
        t2 = Table()
        t2.add_column("公司")
        t2.add_column("岗位")
        t2.add_column("级别")
        t2.add_column("月薪 (SGD)")
        t2.add_column("来源")
        for r in results:
            t2.add_row(
                r.get("company", ""),
                r.get("role", ""),
                r.get("level", ""),
                str(r.get("salary_monthly_sgd", "")),
                r.get("source", ""),
            )
        console.print(t2)
    else:
        console.print("[yellow]无匹配结果。尝试更宽泛的关键词。[/yellow]")


def _add_sample_data():
    """Bootstrap the salary database with known benchmarks."""
    if BENCHMARKS_FILE.exists():
        return

    sample = {
        "last_updated": "2026-07",
        "categories": [
            {"name": "Crypto 交易所 PM 实习", "examples": "Binance, OKX", "range": "SGD 3,500–5,000", "median": "4,000"},
            {"name": "US Big Tech PM 实习", "examples": "Stripe, Google, Meta", "range": "SGD 2,500–4,000", "median": "3,200"},
            {"name": "Regional Tech PM 实习", "examples": "TikTok, Shopee, Grab", "range": "SGD 1,500–3,000", "median": "2,200"},
            {"name": "投行 Tech/Risk 实习", "examples": "GS, JPM, DBS", "range": "SGD 3,500–5,500", "median": "4,500"},
            {"name": "Fintech B+ PM 实习", "examples": "Aspire, StashAway", "range": "SGD 1,500–2,500", "median": "2,000"},
            {"name": "小创业 AI/Data 实习", "examples": "种子轮–A轮", "range": "SGD 800–1,500", "median": "1,200"},
            {"name": "TA/RA (校内)", "examples": "SMU, NUS", "range": "SGD 800–1,500", "median": "1,000"},
        ],
        "entries": [
            {"company": "Binance", "role": "Product Manager", "level": "Intern (BAP)", "salary_monthly_sgd": 4000, "location": "Singapore", "source": "CryptoJobsList"},
            {"company": "Binance", "role": "Product Manager", "level": "Full-time", "salary_monthly_sgd": 10000, "location": "Singapore", "source": "Glassdoor (18 salaries)"},
            {"company": "Binance", "role": "Product Manager", "level": "Senior", "salary_monthly_sgd": 13000, "location": "Singapore", "source": "Glassdoor (7 salaries)"},
            {"company": "OKX", "role": "Product Manager", "level": "Full-time", "salary_monthly_sgd": 9500, "location": "Singapore", "source": "Levels.fyi"},
            {"company": "Stripe", "role": "Software Engineer", "level": "Intern", "salary_monthly_sgd": 6000, "location": "Singapore", "source": "Official job posting"},
            {"company": "Stripe", "role": "Product Manager", "level": "Intern", "salary_monthly_sgd": 3000, "location": "Singapore", "source": "Estimated (SWE -40%)"},
            {"company": "Google", "role": "Software Engineer", "level": "Intern", "salary_monthly_sgd": 3300, "location": "Singapore", "source": "internship.sg"},
            {"company": "TikTok", "role": "Product Manager", "level": "Intern", "salary_monthly_sgd": 2200, "location": "Singapore", "source": "internship.sg"},
            {"company": "TikTok", "role": "Data Analyst", "level": "Intern", "salary_monthly_sgd": 2500, "location": "Singapore", "source": "Glassdoor"},
            {"company": "Shopee", "role": "Product Manager", "level": "Intern", "salary_monthly_sgd": 1800, "location": "Singapore", "source": "Glassdoor (601 salaries)"},
            {"company": "Goldman Sachs", "role": "Summer Analyst (Tech/Risk)", "level": "Intern", "salary_monthly_sgd": 5000, "location": "Singapore", "source": "internship.sg"},
            {"company": "JPMorgan", "role": "Summer Analyst (Tech/Risk)", "level": "Intern", "salary_monthly_sgd": 4500, "location": "Singapore", "source": "internship.sg"},
            {"company": "DBS", "role": "Data Analyst", "level": "Intern", "salary_monthly_sgd": 1800, "location": "Singapore", "source": "Glassdoor"},
            {"company": "Jane Street", "role": "Quant Trader", "level": "Intern", "salary_monthly_sgd": 6500, "location": "Singapore", "source": "internship.sg"},
            {"company": "Fintech Startup (B+)", "role": "Product Manager", "level": "Intern", "salary_monthly_sgd": 2000, "location": "Singapore", "source": "Estimated"},
            {"company": "AI Startup (Seed-A)", "role": "Data/PM", "level": "Intern", "salary_monthly_sgd": 1200, "location": "Singapore", "source": "internsg.com listings"},
            {"company": "SMU/NUS", "role": "TA/RA", "level": "Part-time", "salary_monthly_sgd": 1000, "location": "Singapore", "source": "University rates"},
        ],
    }
    BENCHMARKS_FILE.write_text(json.dumps(sample, ensure_ascii=False, indent=2), encoding="utf-8")
    console.print("[green]已初始化薪资数据库 (data/salary_benchmarks.json)[/green]")
