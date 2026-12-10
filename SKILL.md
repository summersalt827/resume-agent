---
name: Resume Agent
description: AI 求职助手 CLI——生成/优化/定制/翻译简历、六维 JD 匹配打分、ATS 关键词命中、岗位抓取（LinkedIn/Wellfound/MyCareersFuture）、投递追踪与面试准备。触发词："简历定制"、"匹配打分"、"求职 agent"、"resume"。
---

# Resume Agent Skill

Personal AI job-hunting agent. All features run from the terminal, powered by Claude API, local JSON storage.

## When to use

- 用户说「定制简历 / 简历打分 / 求职 agent / resume」时调出
- 拿到 JD 后：匹配打分 → 定制简历 → Cover Letter → 投递追踪
- 找岗位：抓取 LinkedIn / Wellfound / MyCareersFuture

## Prerequisites

```bash
pip install -e .
# .env 需含 ANTHROPIC_API_KEY（可选 NOTION_TOKEN + NOTION_DATABASE_ID）
```

## Commands

```bash
resume-agent          # 交互式菜单（16 个功能，选数字）
```

## Feature map

| # | 功能 | 用途 |
|---|------|------|
| 1 | 生成简历 | 从个人信息生成完整简历 |
| 2 | 优化简历 | 分析润色已有简历 |
| 3 | 六维匹配打分 | JD vs 所有简历版本排名（行业/职能/硬性/年限/语言/技能） |
| 4 | 定制简历 | 按 JD 定制（先 MD 确认 → Chrome headless 出 PDF） |
| 5 | 翻译简历 | 中英互译 |
| 6 | 项目经验库 | 项目 CRUD，供优化时引用 |
| 7 | 投递与面试管理 | 全生命周期追踪 + 每日复盘 |
| 8 | 岗位抓取 | LinkedIn / Wellfound / MyCareersFuture（DuckDuckGo site: 搜索） |
| 9 | Cover Letter | JD + 简历 → 定制求职信 (MD → PDF) |
| 10 | 技能缺口分析 | JD 要求 vs 个人能力，输出学习路线 |
| 11 | 薪资对标 | 按岗位/地区/级别查市场基准 |
| 12 | 面试准备 | STAR 故事库 + 公司研究 + 出题 + 模拟面试 |
| 13 | Setup 初始化 | 导入 CV/证书/LinkedIn/推荐信 |
| 14 | 简历模板 | 行业级模板（fintech/web3/AI/LaTeX） |
| 15 | 渠道管理 | 注册/删除/测试岗位搜索渠道 |
| 16 | ATS 命中检查 | JD 关键词 vs 简历词频（本地运行，不耗 LLM） |

## Critical rules

1. **简历生成必须走 `简历.md` 模板**——4 家公司、strategy + 3 bullets + Case、Education、Skills；先出 MD 给用户确认，确认后才 `markdown → styled HTML → Chrome headless --print-to-pdf` 出 PDF
2. **禁止**用 `utils/resume_formatter.save_pdf()`——它会直接 dump 原始 markdown 不渲染
3. **定制后必须跑验证**：`from agent.validator import verify_facts`——核对生成简历中的数字/日期/公司名 vs 源简历，mismatch 必报
4. **不造假**：所有内容必须能对应源简历；不编造经历/数字
5. 匹配打分 rubric：8-10 优先投 | 6-7 可投 | 5 边缘 | <5 跳过

## Output locations

- 定制简历 → `投递岗位&定制化简历/`
- 基础简历 → `简历/`
- 运行时数据 → `data/`（JSON）

## Notes

- 所有 AI 调用走 `agent/client.py` 的 `stream_claude`（带缓存与重试）
- 岗位抓取结果自动进投递池
- Notion 同步可选，缺配置不影响功能
