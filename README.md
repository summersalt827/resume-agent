<img src="website/img-hero.png" alt="Resume Agent" width="100%">

[![CI](https://github.com/summersalt827/resume-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/summersalt827/resume-agent/actions)
[![Agent Skills](https://img.shields.io/badge/Agent_Skills-compatible-0F172A.svg)](SKILL.md)
[![MIT License](https://img.shields.io/badge/license-MIT-2563EB.svg)](LICENSE)

AI-powered resume assistant — match scoring, generation, customization, translation, job scraping, and interview prep. All from the terminal.

**AI resume builder · ATS resume checker · JD match scoring · mock interview generator · job application tracker** — one open-source loop for job seekers.

## Try it instantly — no install

Paste a JD and your resume in the browser, get results in seconds:

**▶ Live demo: https://laden-bargain-corner-else.trycloudflare.com** *(Shipmas build; link may rotate — the same engine runs locally via `website/`)*

- **ATS keyword gap report** — 100% local, no API calls, instant
- **AI match score** — 6 dimensions, 0-10, with verdict
- **Mock interview** — JD-weighted scenario questions + follow-ups

The CLI below is the full pipeline for power users; the web demo is the zero-friction way to try the engine.

## Quick Start

```bash
# Install from GitHub
pip install git+https://github.com/summersalt827/resume-agent.git

# Or clone and install locally
git clone https://github.com/summersalt827/resume-agent.git
cd resume-agent
pip install -e .

# Add your ANTHROPIC_API_KEY to .env
echo 'ANTHROPIC_API_KEY=sk-ant-...' > .env

# Launch
resume-agent
```

### Install as an Agent Skill (Claude Code / Cursor)

```bash
./install.sh
```

Installs `SKILL.md` to `~/.claude/skills/resume-agent/` and the CLI via pip.
Then just tell your coding agent: 「帮我定制简历」 / 「给这个 JD 打匹配分」.

## Features

<img src="website/img-features.png" alt="Features" width="100%">

| # | Module | Description |
|---|--------|-------------|
| 1 | **Generate** | Fill in your info, AI generates a complete resume (auto-saves .md + .pdf) |
| 2 | **Optimize** | Upload your resume, AI analyzes and suggests improvements |
| 3 | **Match Score** | Paste a JD, AI scores all your resume versions across 6 dimensions |
| 4 | **Customize** | AI tailors your resume to a specific JD (auto-saves .md + .pdf) |
| 5 | **Translate** | Bidirectional Chinese ↔ English translation |
| 6 | **Projects** | CRUD for project experience, referenced during optimization |
| 7 | **Tracker** | Full application lifecycle tracking + end-of-day review |
| 8 | **Job Scraping** | Search LinkedIn / Wellfound / MyCareersFuture, AI translates JDs |
| 9 | **Fact Check** | Verify every number/date/company in a generated resume against the source (local, no LLM) — no invented facts |

## Workflow & Scoring

<img src="website/img-workflow.png" alt="Workflow" width="100%">

### Matching Rubric (6 dimensions / 10-point scale)

| Dimension | Score | Logic |
|-----------|-------|-------|
| Industry Fit | 0-2 | Same industry=2, adjacent=1, unrelated=0 |
| Role Fit | 0-2 | 70%+ core duties covered=2, 30-70%=1 |
| Hard Requirements | 0-1 | Degree/license/years all met=1 |
| Experience Years | 0-1 | JD requirement ≤ actual experience=1 |
| Language/Region | 0-2 | Full match=2, partial=1 |
| Skills/Tools | 0-2 | 70%+ skills met=2, core skill missing=0 |

> **8-10** priority apply | **6-7** okay | **5** borderline | **< 5** skip

### Standard Pipeline

```
Receive JD → Match Score → Customize Resume → Add to Pool
    → Scrape Jobs → Mock Interview → Calendar Sync → Daily Review
```

## Job Scraping

<img src="website/img-scraping.png" alt="Job Scraping" width="100%">

| Platform | Method | Scope |
|----------|--------|-------|
| LinkedIn | DuckDuckGo `site:linkedin.com/jobs/view` | Global, keyword search |
| Wellfound | DuckDuckGo `site:wellfound.com/jobs` | Startups, past week |
| MyCareersFuture | DuckDuckGo `site:mycareersfuture.gov.sg` | Singapore gov, past month |

All scraped jobs are parsed by Claude, displayed in a table, and batch-added to your application pool.

## Interview Prep

<img src="website/img-interview.png" alt="Interview Prep" width="100%">

Mock interviews start immediately after resume customization — no need to wait for an interview invitation.

## Project Structure

```
resume-agent/
├── main.py                  # CLI entry point
├── agent/                   # Core modules
│   ├── generator.py         # Resume generation
│   ├── customizer.py        # JD-tailored customization
│   ├── matcher.py           # 6-dimension scoring
│   ├── optimizer.py         # Resume optimization
│   ├── translator.py        # CN ↔ EN translation
│   ├── linkedin_jobs.py     # LinkedIn scraper
│   ├── wellfound_jobs.py    # Wellfound scraper
│   ├── mycareersfuture_jobs.py  # MCF scraper
│   ├── job_scraper_menu.py  # Unified scraper menu
│   ├── daily_job_scanner.py # Automated daily scan
│   ├── project_experience.py # Project CRUD
│   ├── applicant_tracker.py # Application + interview tracking
│   └── validator.py          # Anti-hallucination fact check (numbers/dates/companies)
├── prompts/                 # Claude system prompts
├── utils/                   # Resume parsing, formatting, Notion sync
├── data/                    # JSON storage
└── website/                 # Project website
```

## Use cases

- **Applying to many roles**: score every JD against your resume versions in seconds; only apply where you score 8+
- **ATS rejections**: find the exact keywords the ATS wants but your resume lacks, then close the gaps with real experience
- **Interview readiness**: get JD-weighted mock questions the moment you tailor a resume — drill before the invite arrives
- **Job search ops**: scrape LinkedIn / Wellfound / MyCareersFuture into one pool, track every application to feedback

## How it compares

| Tool | Focus | Resume Agent difference |
|------|-------|------------------------|
| Reactive-Resume | Visual resume builder (privacy-first) | AI tailoring + JD scoring, not just formatting |
| Resume-Matcher | 6-dim JD scoring (local LLM) | Adds fact-checked customization, interview prep, job scraping in one loop |
| career-ops | Full-stack job search agent | Your API key, your data, your machine — no SaaS account, MIT license |
| ai-job-search | "Fork it and own it" job search | Focused resume side + anti-hallucination validator on every output |

## Tech Stack

**Python** · **Claude API** (Anthropic SDK) · **Rich** (terminal UI) · **fpdf2** (PDF generation) · **PyMuPDF** (PDF parsing) · **DuckDuckGo Search** · **Notion API** (optional sync)

## License

MIT
