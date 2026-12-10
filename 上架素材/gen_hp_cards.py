"""Generate 横评 card series (6 PNG @2x) for 小红书."""
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent

CSS = """
:root {
  --bg: #faf9f5; --card: #ffffff; --dark: #1a1918;
  --fg1: #141413; --fg2: #30302e; --fg3: #87867f;
  --border: #e8e6dc; --accent: #d97757; --accent-light: #fdf0eb;
  --accent-border: #f5dbd0; --green: #629987; --green-light: #ebf5f1;
  --blue: #6a9bcc; --blue-light: #eef4fa;
}
* { margin: 0; padding: 0; box-sizing: border-box; }
body { background: #fff; font-family: Inter, "PingFang SC", "Hiragino Sans GB", sans-serif; }
.card { width: 1080px; height: 1440px; background: var(--bg); position: relative; overflow: hidden; }
.top-bar { height: 4px; background: var(--accent); }
.wrap { padding: 0 56px; }
.hero { text-align: center; padding: 84px 0 48px; }
.badge {
  display: inline-flex; align-items: center; gap: 10px;
  font-size: 17px; font-weight: 700; letter-spacing: 1.5px;
  color: var(--accent); background: var(--accent-light);
  border: 1.5px solid var(--accent-border); border-radius: 100vw;
  padding: 12px 24px; margin-bottom: 34px;
}
.badge-dot { width: 10px; height: 10px; border-radius: 50%; background: var(--accent); }
h1 { font-size: 64px; font-weight: 800; line-height: 1.18; color: var(--fg1); letter-spacing: -1px; }
h1 .hl { color: var(--accent); }
.sub { font-size: 24px; color: var(--fg2); margin-top: 26px; line-height: 1.6; font-weight: 500; }
.insight {
  background: var(--dark); border-radius: 24px; padding: 44px 48px;
  text-align: center; margin-top: 40px;
}
.insight-label { font-size: 14px; font-weight: 700; letter-spacing: 2px; color: #a1a09e; margin-bottom: 12px; }
.insight-text { font-size: 30px; font-weight: 700; color: #faf9f5; line-height: 1.5; }
.insight-text .hl { color: var(--accent); }
.foot {
  position: absolute; bottom: 34px; left: 0; right: 0;
  text-align: center; font-size: 15px; color: var(--fg3);
}
.row { display: flex; gap: 14px; }
.cell {
  background: var(--card); border: 1px solid var(--border); border-radius: 20px;
  padding: 26px 22px; flex: 1; text-align: center;
}
.cell .val { font-size: 38px; font-weight: 800; color: var(--accent); }
.cell .val.green { color: var(--green); }
.cell .val.blue { color: var(--blue); }
.cell .k { font-size: 17px; color: var(--fg2); margin-top: 8px; font-weight: 600; }
.cell .d { font-size: 14px; color: var(--fg3); margin-top: 6px; line-height: 1.5; }
.h2 { font-size: 34px; font-weight: 800; color: var(--fg1); margin: 14px 0 22px; }
.h2 .hl { color: var(--accent); }
.list-item {
  background: var(--card); border: 1px solid var(--border); border-radius: 18px;
  padding: 22px 26px; margin-bottom: 14px; display: flex; gap: 20px; align-items: flex-start;
}
.list-num {
  width: 44px; height: 44px; border-radius: 50%; background: var(--accent-light);
  color: var(--accent); font-weight: 800; font-size: 20px;
  display: flex; align-items: center; justify-content: center; flex-shrink: 0;
}
.list-item .t { font-size: 21px; font-weight: 700; color: var(--fg1); }
.list-item .d { font-size: 16px; color: var(--fg3); margin-top: 6px; line-height: 1.55; }
.dim-row { display: flex; align-items: center; gap: 14px; margin-bottom: 12px; }
.dim-row .name { width: 130px; font-size: 19px; font-weight: 700; color: var(--fg1); }
.dim-row .wt { width: 64px; font-size: 16px; color: var(--accent); font-weight: 700; text-align: right; }
.dim-row .bar-bg { flex: 1; height: 18px; background: var(--border); border-radius: 9px; overflow: hidden; }
.dim-row .bar { height: 100%; background: var(--accent); border-radius: 9px; }
.dim-row .bar.green { background: var(--green); }
.note {
  background: var(--blue-light); border: 1px solid var(--blue); border-radius: 18px;
  padding: 22px 26px; font-size: 17px; color: var(--fg2); line-height: 1.6; margin-top: 18px;
}
.note b { color: var(--blue); }
table { width: 100%; border-collapse: separate; border-spacing: 0; background: var(--card);
  border: 1px solid var(--border); border-radius: 18px; overflow: hidden; }
th { font-size: 14px; color: var(--fg3); font-weight: 600; padding: 14px 6px; background: var(--bg); }
td { font-size: 16px; text-align: center; padding: 13px 6px; border-top: 1px solid var(--border); color: var(--fg2); }
td.name { text-align: left; font-weight: 700; color: var(--fg1); font-size: 15px; padding-left: 18px; }
td .s { font-size: 13px; color: var(--fg3); font-weight: 500; }
td.good { color: var(--green); font-weight: 700; }
td.mid { color: var(--fg1); font-weight: 600; }
td.bad { color: var(--accent); font-weight: 700; }
tr.me td { background: var(--accent-light); }
td.total { font-weight: 800; color: var(--accent); font-size: 18px; }
.podium { display: flex; gap: 14px; }
.podium .p { flex: 1; background: var(--card); border: 1px solid var(--border); border-radius: 20px; padding: 26px 22px; }
.podium .p.me { border: 2px solid var(--accent); background: var(--accent-light); }
.podium .rank { font-size: 15px; font-weight: 800; letter-spacing: 1px; color: var(--fg3); }
.podium .p.me .rank { color: var(--accent); }
.podium .score { font-size: 44px; font-weight: 800; color: var(--fg1); margin: 10px 0 4px; }
.podium .p.me .score { color: var(--accent); }
.podium .pname { font-size: 18px; font-weight: 700; color: var(--fg1); line-height: 1.35; }
.podium .pdesc { font-size: 14.5px; color: var(--fg3); margin-top: 10px; line-height: 1.55; }
.podium .tag { display: inline-block; font-size: 13px; font-weight: 700; margin-top: 12px;
  padding: 5px 12px; border-radius: 100vw; }
.tag.plus { background: var(--green-light); color: var(--green); }
.tag.minus { background: var(--accent-light); color: var(--accent); }
.linkrow { text-align: center; font-size: 20px; color: var(--fg2); margin-top: 18px; }
.linkrow code { background: var(--card); border: 1px solid var(--border); border-radius: 10px;
  padding: 6px 14px; font-size: 19px; color: var(--accent); font-weight: 700; }
.service {
  background: var(--card); border: 1.5px solid var(--accent-border); border-radius: 22px;
  padding: 30px 34px; margin-top: 26px; text-align: center;
}
.service .st { font-size: 26px; font-weight: 800; color: var(--fg1); }
.service .sd { font-size: 17px; color: var(--fg3); margin-top: 10px; line-height: 1.6; }
.service .price { font-size: 22px; font-weight: 800; color: var(--accent); margin-top: 14px; }
"""

CARDS = [
("hp-01-cover", """
<div class="top-bar"></div>
<div class="wrap">
  <div class="hero">
    <div class="badge"><span class="badge-dot"></span>GITHUB 横评 · AI 求职 AGENT</div>
    <h1>我把 GitHub 上<br><span class="hl">7 个 AI 求职 Agent</span><br>全测了一遍</h1>
    <div class="sub">从简历定制到自动投递<br>谁是真干活，谁是 demo</div>
  </div>
  <div class="podium">
    <div class="p me"><div class="rank">NO.1 · 我做的</div><div class="score">6.9</div>
      <div class="pname">resume-agent</div>
      <div class="pdesc">16 模块全链路，防幻觉验证刚上线</div>
      <span class="tag plus">广度全场第一</span></div>
    <div class="p"><div class="rank">NO.2 · 183⭐</div><div class="score">6.3</div>
      <div class="pname">job-application-agent</div>
      <div class="pdesc">npm + CI + 隐私设计，工程化天花板</div>
      <span class="tag plus">工程化 9/10</span></div>
    <div class="p"><div class="rank">NO.3 · 46⭐</div><div class="score">6.1</div>
      <div class="pname">OfferOS</div>
      <div class="pdesc">申请后智能 + 步骤回放，AI 深度最亮</div>
      <span class="tag minus">pre-alpha</span></div>
  </div>
  <div class="insight">
    <div class="insight-label">核心发现</div>
    <div class="insight-text">第 1 名是我自己做的<br>但我会告诉你它为什么值得<br><span class="hl">以及它哪里不如人</span></div>
  </div>
  <div class="foot">小H的AI进化论 · 数据截至 2026-12-10</div>
</div>
"""),
("hp-02-method", """
<div class="top-bar"></div>
<div class="wrap">
  <div class="hero" style="padding-bottom: 30px;">
    <div class="badge"><span class="badge-dot"></span>打分口径</div>
    <h1>6.9 分<br>是怎么打出来的</h1>
  </div>
  <div class="dim-row"><div class="name">功能广度</div><div class="wt">25%</div><div class="bar-bg"><div class="bar" style="width:90%"></div></div></div>
  <div class="dim-row"><div class="name">AI / Agent 深度</div><div class="wt">20%</div><div class="bar-bg"><div class="bar" style="width:70%"></div></div></div>
  <div class="dim-row"><div class="name">工程化与分发</div><div class="wt">10%</div><div class="bar-bg"><div class="bar" style="width:50%"></div></div></div>
  <div class="dim-row"><div class="name">文档与展示</div><div class="wt">15%</div><div class="bar-bg"><div class="bar" style="width:80%"></div></div></div>
  <div class="dim-row"><div class="name">社区验证</div><div class="wt">5%</div><div class="bar-bg"><div class="bar" style="width:20%"></div></div></div>
  <div class="dim-row"><div class="name">商业准备</div><div class="wt">25%</div><div class="bar-bg"><div class="bar" style="width:60%"></div></div></div>
  <div class="note"><b>权重为什么这样定：</b>按「12 月要出单」的目标加权——
  功能广度和商业准备占一半；社区星数只占 5%，因为星数高不等于能落地。</div>
  <div class="note" style="border-color: var(--accent-border); background: var(--accent-light);"><b>诚实声明：</b>打分基于公开 README + 仓库元数据（数据截至 2026-12-10），非逐行代码审计；我给自己项目打分存在主场优势，欢迎复测指正。</div>
  <div class="insight">
    <div class="insight-label">评分样本</div>
    <div class="insight-text">sharzoy/auto-job-apply<br><span class="hl">202⭐</span> 但综合只有 <span class="hl">6.0</span><br>星数高 ≠ 综合分高</div>
  </div>
  <div class="foot">小H的AI进化论 · 完整矩阵见第 5 张</div>
</div>
"""),
("hp-03-top3", """
<div class="top-bar"></div>
<div class="wrap">
  <div class="hero" style="padding-bottom: 30px;">
    <div class="badge"><span class="badge-dot"></span>TOP 3 深度拆解</div>
    <h1>前三名<br>各赢在哪</h1>
  </div>
  <div class="podium" style="flex-direction: column;">
    <div class="p me" style="display:flex; gap:24px; align-items:center; text-align:left; padding:28px 30px;">
      <div style="text-align:center; flex-shrink:0;"><div class="rank">NO.1</div><div class="score">6.9</div></div>
      <div><div class="pname" style="font-size:22px;">resume-agent（我做的）</div>
        <div class="pdesc" style="font-size:16px;">16 个模块：生成 / 优化 / 六维打分 / 定制 / 翻译 / 三平台抓岗 / 投递追踪 / 面试准备 / ATS 命中……全链路唯一闭环。</div>
        <span class="tag plus">广度 9/10</span> <span class="tag minus">工程化 5/10</span></div>
    </div>
    <div class="p" style="display:flex; gap:24px; align-items:center; text-align:left; padding:28px 30px;">
      <div style="text-align:center; flex-shrink:0;"><div class="rank">NO.2 · 183⭐</div><div class="score">6.3</div></div>
      <div><div class="pname" style="font-size:22px;">vaibhavarora14/job-application-agent</div>
        <div class="pdesc" style="font-size:16px;">npm 分发 + CI badge + 隐私设计（一份已核验简历、拒绝编造声明、SSO 暂停）——工程化教科书。</div>
        <span class="tag plus">工程化 9/10</span> <span class="tag minus">广度 6/10</span></div>
    </div>
    <div class="p" style="display:flex; gap:24px; align-items:center; text-align:left; padding:28px 30px;">
      <div style="text-align:center; flex-shrink:0;"><div class="rank">NO.3 · 46⭐</div><div class="score">6.1</div></div>
      <div><div class="pname" style="font-size:22px;">averatec0773/OfferOS</div>
        <div class="pdesc" style="font-size:16px;">「点投递之后才开始智能」：追踪卡住的申请、记住表单问题、每个答案回放推理步骤。</div>
        <span class="tag plus">AI 深度 9/10</span> <span class="tag minus">pre-alpha</span></div>
    </div>
  </div>
  <div class="insight">
    <div class="insight-label">赢家共同点</div>
    <div class="insight-text">都在做同一件事：<span class="hl">防幻觉验证</span><br>没人敢让 AI 裸写简历就交出去</div>
  </div>
  <div class="foot">小H的AI进化论 · 数据截至 2026-12-10</div>
</div>
"""),
("hp-04-rest", """
<div class="top-bar"></div>
<div class="wrap">
  <div class="hero" style="padding-bottom: 30px;">
    <div class="badge"><span class="badge-dot"></span>其余 4 家速评</div>
    <h1>没进前三的<br>也不是省油的灯</h1>
  </div>
  <div class="list-item"><div class="list-num">4</div>
    <div><div class="t">sharzoy/auto-job-apply · 6.0 分 · 202⭐</div>
      <div class="d">中文 Skill 形态 + A/B/C 打分 + 人工确认投递（拒绝无人值守群发）。4 个月 202⭐ 证明中文求职 agent 需求真实存在——和我的项目同赛道同形态。</div></div></div>
  <div class="list-item"><div class="list-num">5</div>
    <div><div class="t">SankaiAI/ats-optimized-resume-agent-skill · 5.9 分 · 121⭐</div>
      <div class="d">单点极致：master resume + JD → 定制 docx。一键安装脚本覆盖 Claude Code / Cursor / Windsurf / OpenClaw 多平台。</div></div></div>
  <div class="list-item"><div class="list-num">6</div>
    <div><div class="t">NullSpace-BitCradle/ats-resume-agent · 5.8 分 · 16⭐</div>
      <div class="d">validator 鼻祖：AI 生成后逐项核对数字/日期/证书/技能 vs 源文档，CI 自动构建模板。星最少，防幻觉做得最绝。</div></div></div>
  <div class="list-item"><div class="list-num">7</div>
    <div><div class="t">Yirzzzz/Resume-agent · 5.0 分 · 92⭐</div>
      <div class="d">TypeScript Web 编辑器（仿超级简历）：模块化编辑 + 实时 PDF 导出。形态是网页不是 agent，AI 成分最薄。</div></div></div>
  <div class="insight">
    <div class="insight-label">看完 7 个项目的结论</div>
    <div class="insight-text">2026 年这赛道的主流形态<br>已经从「脚本」换代成<br><span class="hl">Agent Skill + 一键安装</span></div>
  </div>
  <div class="foot">小H的AI进化论 · 数据截至 2026-12-10</div>
</div>
"""),
("hp-05-matrix", """
<div class="top-bar"></div>
<div class="wrap">
  <div class="hero" style="padding: 64px 0 30px;">
    <div class="badge"><span class="badge-dot"></span>完整打分矩阵</div>
    <h1>7 项目 × 6 维度<br>一张表看全</h1>
  </div>
  <table>
    <tr><th style="width:200px; text-align:left; padding-left:18px;">项目</th><th>广度</th><th>AI</th><th>工程</th><th>文档</th><th>社区</th><th>商业</th><th>综合</th></tr>
    <tr class="me"><td class="name">resume-agent<br><span class="s">1⭐ · 我做的</span></td><td class="good">9</td><td class="mid">7</td><td class="bad">5</td><td class="good">8</td><td class="bad">2</td><td class="mid">6</td><td class="total">6.9</td></tr>
    <tr><td class="name">job-application-agent<br><span class="s">183⭐</span></td><td class="mid">6</td><td class="good">8</td><td class="good">9</td><td class="good">8</td><td class="mid">6</td><td class="bad">3</td><td class="total">6.3</td></tr>
    <tr><td class="name">OfferOS<br><span class="s">46⭐</span></td><td class="mid">6</td><td class="good">9</td><td class="good">8</td><td class="good">9</td><td class="bad">3</td><td class="bad">2</td><td class="total">6.1</td></tr>
    <tr><td class="name">auto-job-apply<br><span class="s">202⭐</span></td><td class="mid">7</td><td class="mid">7</td><td class="bad">5</td><td class="mid">7</td><td class="mid">6</td><td class="bad">4</td><td class="total">6.0</td></tr>
    <tr><td class="name">ats-resume-skill<br><span class="s">121⭐</span></td><td class="bad">4</td><td class="good">8</td><td class="mid">7</td><td class="mid">7</td><td class="bad">5</td><td class="bad">5</td><td class="total">5.9</td></tr>
    <tr><td class="name">ats-resume-agent<br><span class="s">16⭐</span></td><td class="bad">4</td><td class="good">9</td><td class="good">8</td><td class="mid">7</td><td class="bad">2</td><td class="bad">4</td><td class="total">5.8</td></tr>
    <tr><td class="name">Resume-agent (web)<br><span class="s">92⭐</span></td><td class="bad">5</td><td class="bad">5</td><td class="mid">6</td><td class="mid">6</td><td class="bad">5</td><td class="bad">4</td><td class="total">5.0</td></tr>
  </table>
  <div class="note" style="margin-top: 20px;">权重：广度 25 · AI 深度 20 · 工程 10 · 文档 15 · 社区 5 · 商业 25（按出单目标）</div>
  <div class="insight">
    <div class="insight-label">规律</div>
    <div class="insight-text">AI 深度 ≥8 的赢家<br>全部自带<span class="hl">防幻觉验证</span><br>这是这条赛道的入场券</div>
  </div>
  <div class="foot">小H的AI进化论 · 数据截至 2026-12-10 · 完整口径见第 2 张</div>
</div>
"""),
("hp-06-cta", """
<div class="top-bar"></div>
<div class="wrap">
  <div class="hero" style="padding-bottom: 30px;">
    <div class="badge"><span class="badge-dot"></span>被评测完的结果</div>
    <h1>我的 resume-agent<br><span class="hl">刚补齐了两块短板</span></h1>
    <div class="sub">横评不是白做的，输在哪就补哪</div>
  </div>
  <div class="list-item"><div class="list-num">1</div>
    <div><div class="t">防幻觉验证器（validator）今日上线</div>
      <div class="d">每次定制后自动核对数字 / 日期 / 公司名 / 邮箱 vs 源简历——编造的「Faker Inc」「320K」全部被抓出来。不编造，是底线。</div></div></div>
  <div class="list-item"><div class="list-num">2</div>
    <div><div class="t">Agent Skill 分发形态补齐</div>
      <div class="d">SKILL.md + install.sh 一键装进 Claude Code；CI 测试 + GitHub topics 元数据已上线。</div></div></div>
  <div class="linkrow">GitHub <code>summersalt827/resume-agent</code></div>
  <div class="service">
    <div class="st">不想自己跑 agent？</div>
    <div class="sd">AI 管线 + 人工把关：你发 JD，我出六维打分 + 定制简历 + 每个改动对应的 JD 关键词<br>md + PDF 交付，24-72h 出稿</div>
    <div class="price">¥50 起 · 首单仅 ¥10（每人一次）</div>
  </div>
  <div class="note" style="margin-top: 20px;"><b>口径声明：</b>AI 辅助 ≠ 代笔吹水——所有内容基于你的真实经历，样例说话，不接造假单。</div>
  <div class="foot">小H的AI进化论 · 评论区扣「简历」或看主页</div>
</div>
"""),
]

html = "<!DOCTYPE html><html lang='zh-CN'><head><meta charset='UTF-8'><style>" + CSS + "</style></head><body>"
for name, body in CARDS:
    html += f'<section class="card" id="{name}">{body}</section>'
html += "</body></html>"

html_path = OUT / "hp-cards.html"
html_path.write_text(html)
print("wrote", html_path)

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1080, "height": 1440}, device_scale_factor=2)
    page.goto(html_path.as_uri())
    for i, sec in enumerate(page.locator("section.card").all(), start=1):
        sec.screenshot(path=str(OUT / f"hp-{i:02d}-{CARDS[i-1][0].split('-', 2)[2]}.png"))
        print("shot", i)
    browser.close()
print("done")
