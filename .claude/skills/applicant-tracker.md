# Applicant Tracker Skill

Track job applications, interviews, and feedback. Zero AI calls — pure local JSON persistence.

## Data Files

```
data/applications.json   → 投递记录
data/interviews.json     → 面试记录
data/resume_feedback.json → 面试反馈
```

## Quick Operations

All via Python one-liners. Always use `ensure_ascii=False, indent=2` for JSON output.

### Read

```python
import json
apps = json.load(open('data/applications.json'))
# filter by status
[a for a in apps if a['status'] == '已约面']
# filter by date range
[a for a in apps if '2026.06.21' <= a.get('applied_date','') <= '2026.06.21']
```

### Add

```python
apps = json.load(open('data/applications.json'))
apps.append({
    'company': 'CompanyName',
    'position': 'Role',
    'channel': 'LinkedIn',        # see channel list below
    'resume_version': '简历路径.pdf',
    'location': 'Remote',
    'url': '',
    'salary': '',
    'status': '已投递',
    'applied_date': '2026.06.21',
    'match_score': '',
    'notes': ''
})
json.dump(apps, open('data/applications.json','w'), ensure_ascii=False, indent=2)
```

### Update

```python
apps = json.load(open('data/applications.json'))
for a in apps:
    if 'CompanyName' in a.get('company',''):
        a['status'] = '已约面'
        a['notes'] = (a.get('notes','') + ' 新备注').strip()
json.dump(apps, open('data/applications.json','w'), ensure_ascii=False, indent=2)
```

### Interview + Calendar Sync

```python
# Add interview record
interviews = json.load(open('data/interviews.json'))
interviews.append({
    'company': 'CompanyName',
    'position': 'Role',
    'round': '一面',
    'date': '2026.06.23',
    'duration': '60分钟',
    'format': '线上',
    'interviewer': '',
    'notes': ''
})
json.dump(interviews, open('data/interviews.json','w'), ensure_ascii=False, indent=2)

# Sync to macOS calendar
# osascript: tell Calendar → calendar "工作" → make new event
```

## Data Model

### Application Statuses

| 编号 | 状态 | 说明 |
|------|------|------|
| 1 | 待投递 | Not yet applied |
| 2 | 已投递 | Applied, waiting |
| 3 | 简历筛选中 | Resume screening |
| 4 | 笔试 | Written test |
| 5 | 一面 | First round |
| 6 | 二面 | Second round |
| 7 | 三面/HR面 | Third/HR round |
| 8 | 录用 | Offer |
| 9 | 已拒绝 | Rejected |
| 10 | 不合适 | Not a fit |

### Channels

小羚(SmartDeer) / Boss直聘 / LinkedIn / Welljob / 公司官网 / 小羚不卷 / CryptoJobsList / Web3.career / DeJob/PANews / Wellfound / YC / 即刻 / ProductHunt / RemoteOK / Upwork / Twitter/X / 内推 / 猎头 / 其他

### Feedback Categories (8 classes)

| 编号 | 类目 | 说明 |
|------|------|------|
| 1 | 项目深度 | 项目经验深度与复杂度 |
| 2 | 技术广度 | 技术栈与前沿技术 |
| 3 | 系统设计 | 系统设计与架构 |
| 4 | 问题解决 | 问题拆解与解决思路 |
| 5 | 业务理解 | 业务理解与产品思维 |
| 6 | 沟通表达 | 沟通表达与逻辑 |
| 7 | 算法编码 | 算法与编码能力 |
| 8 | 综合素质 | 综合素质与文化匹配 |

## Interview Calendar Sync Template

```bash
osascript -e 'tell application "Calendar" to tell calendar "工作" to make new event with properties {summary:"{Company} - {Role} 面试", start date:date "YYYY-MM-DD HH:MM:SS", end date:date "YYYY-MM-DD HH:MM:SS", description:"{details}"}'
```

Date format must be `2026-06-23 18:00:00` — NOT natural language dates.

## How to Use

When user says:
- "投递清单" → read + display applications.json with summary stats
- "加投递" → add application record
- "更新状态" → update application status
- "已约面" → update status + sync calendar + add interview record
- "今日总结" / "over" → filter today's records, show counts by channel
