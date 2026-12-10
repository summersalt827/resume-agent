# Resume Agent

AI-powered resume assistant CLI. Generate, optimize, customize, translate resumes using Claude API.

## Setup

```bash
pip install git+https://github.com/summersalt827/resume-agent.git
# or: pip install -e .
```

Requires `ANTHROPIC_API_KEY` in `.env`. Optionally `NOTION_TOKEN` + `NOTION_DATABASE_ID` for Notion sync.

## Architecture

```
main.py              # CLI entry point (interactive menu)
agent/
  client.py           # Anthropic API client with caching & retry
  generator.py        # Generate resume from user info
  optimizer.py        # Polish and improve existing resume
  matcher.py          # Score all resume versions against a JD
  customizer.py       # Tailor resume to a specific JD
  translator.py       # Chinese ↔ English resume translation
  project_experience.py  # Manage reusable project experience library
  applicant_tracker.py   # Track applications, interviews, feedback
  job_scraper_menu.py    # Menu for job scraping
  linkedin_jobs.py       # LinkedIn job search
  wellfound_jobs.py      # Wellfound job search
  mycareersfuture_jobs.py # MyCareersFuture job search
  daily_job_scanner.py   # Scheduled daily job scan
  validator.py          # Anti-hallucination fact check (numbers/dates/companies, local)
prompts/
  system_prompts.py  # Claude system prompts for each feature
utils/
  resume_parser.py    # Extract text from md/pdf/docx
  resume_formatter.py # Save to md/pdf
  notion_sync.py      # Bidirectional Notion sync
scripts/              # One-off resume build/generate scripts
templates/            # Resume templates (extensible)
data/                 # Runtime JSON data (applications, projects, etc.)
website/              # Landing page
```

## Key patterns

- All agents import `from agent.client import stream_claude` for AI calls
- Output goes to `投递岗位&定制化简历/` (customized resumes), `简历/` (base resumes)
- System prompts in `prompts/system_prompts.py` are specialized per feature
- Notion sync is optional — features work without it
- Job scrapers push results into the applicant tracker flow
- **Fact check after every customization**: `agent/customizer.py` automatically runs `agent/validator.py` (`verify_facts`) — every number/date/company/email/phone in the output must exist in the source resume or JD; mismatches print a ⚠️ report. Menu item 17 runs it manually. Never keep invented facts.

## Resume generation rules (CRITICAL)

**Always follow this workflow when customizing a resume:**
1. Read `简历.md` to confirm the template structure
2. Generate the MD file following the template EXACTLY — 4 companies, strategy + 3 bullets + Case, Education, Skills
3. Show MD to user for review
4. Only after MD is confirmed, generate PDF via: `markdown` → styled HTML → Chrome headless `--print-to-pdf`
   - Use Python `markdown` library with `extra` extension to convert MD → HTML
   - Wrap in styled HTML with PingFang SC font, 11px, proper margins
   - Run: `"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --print-to-pdf=<output.pdf> file://<temp.html>`
   - Do NOT use `utils/resume_formatter.save_pdf()` — it dumps raw markdown text without rendering
5. NEVER skip MD and go directly to PDF

## Daily Job Application Workflow (CRITICAL)

**Platform order (fixed):** LinkedIn → Wellfound + YC Jobs → 小羚不卷/茶蛋/小红书官网 → SmartDeer + Boss直聘

### YC Jobs — 5-Step Process

1. **Search & filter** — ycombinator.com/jobs, search growth/marketing/operations. **Prioritize fully remote or APAC remote** (SG/HK/IN). **Exclude US-base** unless visa sponsorship explicitly stated.
2. **Match scoring** — 6-dimension 10-point rubric (行业/职能/硬性/年限/语言/技能). ≥7 = priority, 5-6 = candidate, <5 = skip.
3. **Deep research** — open website, trial product 5 min, search for YC launch posts, media coverage, podcasts. Understand: what it does, who it sells to, what stage, consumer brands/subsidiaries.
4. **Find founder & draft outreach** — find founder X account from YC page or website. Watch recent tweets. Draft X DM or email: product impression + what you can do + data-backed proof.
5. **X DM first, email/YC apply as backup** — YC founders are highly active on X; DM response rate >> official application.

### YC Cold Outreach — Iteration Rule

If email/DM gets no reply: **do NOT revisit the first draft**. Redraft from scratch each time based on latest thinking. Avoid anchoring on old framework.

## Common tasks

- **Add a new feature**: Create `agent/feature.py` with a `run_feature()` entry, add menu item in `main.py`
- **Tune AI output**: Edit the corresponding prompt in `prompts/system_prompts.py`
- **Add a resume template**: Place in `templates/`, reference from generator or scripts
