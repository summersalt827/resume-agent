# Job Hunt Skill

Daily job application workflow: platform order, JD processing, YC outreach, and application tracking.

## What this skill does

Guides the complete daily job hunting routine — scanning platforms in fixed order, processing JDs through translation→matching→customization, executing the YC 5-step outreach flow, and tracking all applications.

## 1. Daily Platform Order (fixed)

LinkedIn → Wellfound + YC Jobs → 小羚不卷/茶蛋/小红书官网 → SmartDeer + Boss直聘

Run each platform in sequence, do not skip.

## 2. JD Processing Pipeline

When user sends a JD:
1. **Translate** JD to Chinese
2. **Score** against 6-dimension rubric (行业/职能/硬性/年限/语言/技能, max 10pts)
3. **<5 pts** = skip. **5-6** = candidate, user decides. **7+** = proceed.
4. **Save JD** to `投递岗位&定制化简历/{Company}-{Position}-JD.md`
5. **Customize resume** — match against all base resume versions, pick best, generate .md → user review → PDF
6. **Record** in `data/applications.json`

## 3. YC Jobs — 5-Step Process

1. **Search & filter** — ycombinator.com/jobs. Keywords: growth / marketing / operations. **Prioritize fully remote or APAC remote** (SG/HK/IN). **Exclude US-based** unless visa sponsorship explicitly stated.
2. **Match score** — quick 6-dimension scoring. ≥7 = priority.
3. **Deep research** (only after confirming interest) — open website, trial product 5 min, search YC launch posts / media / podcasts. Understand product, customers, stage, brands.
4. **Find founder X + draft outreach** — find founder from YC page or website. Watch recent tweets. Draft DM or email: product impression + what you can do + data proof.
5. **X DM first, email/YC apply as backup** — YC founders highly active on X, DM response rate >> official application.

## 4. YC Cold Outreach Iteration Rule

If email/DM gets no reply: **do NOT revisit the first draft**. Redraft from scratch based on latest thinking. Avoid anchoring.

## 5. Filtering Rules

- **Exclude US-base** unless visa sponsorship or worldwide remote explicitly stated
- **Skip pure sales roles** (Account Executive, BD, Sales Manager) — user has zero sales experience
- **Skip pure HR, Finance, Admin, EA roles** — not user's direction
- **Skip roles with hard requirements user clearly doesn't meet** (e.g., CPA, native Japanese, CS degree + SWE experience)

## How to use

When the user says:
- "开始投递" / "扫岗" → run through daily platform order
- "翻译并匹配" → process JD through pipeline (step 2)
- "YC" / "看YC" → run YC 5-step process
- "投递清单" / "投递情况" → show applications summary
- "over" / "今日总结" → end-of-day review
