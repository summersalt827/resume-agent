import markdown, os, shutil
from pathlib import Path

base = Path.home() / 'Desktop/Projects/resume-agent/投递岗位&定制化简历'
jobs = [
    ('Quorum', 'He Yuxian - Founding Product Manager'),
    ('FullSpec', 'He Yuxian - Growth Lead'),
    ('Modality', 'He Yuxian - GTM Marketing Manager'),
    ('Amazon', 'He Yuxian - APJ GTM BD Manager'),
    ('Databricks', 'He Yuxian - Sr Deployment Strategist'),
    ('Preflop', 'He Yuxian - Founding Growth Lead'),
]

style = '''
<html><head><meta charset="utf-8">
<style>
@page { size: A4; margin: 14mm 14mm 14mm 14mm; }
body { font-family: "PingFang SC", "Inter", sans-serif; font-size: 11px; line-height: 1.45; color: #111; width: 100%; }
h1 { font-size: 17px; margin: 0 0 2px 0; }
h2 { font-size: 12.5px; border-bottom: 1px solid #999; padding-bottom: 2px; margin: 10px 0 5px 0; text-transform: uppercase; letter-spacing: 0.4px; }
h3 { font-size: 11.5px; margin: 8px 0 2px 0; }
p { margin: 2px 0; }
ul { margin: 2px 0 4px 0; padding-left: 16px; }
li { margin: 1.5px 0; }
blockquote { margin: 2px 0; padding: 0; border: none; }
blockquote p { margin: 1px 0; }
strong { font-weight: 600; }
</style></head><body>%s</body></html>
'''

chrome = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
dest = Path.home() / 'Desktop/求职'

for folder, name in jobs:
    d = base / folder
    md_path = d / f'{name}.md'
    pdf_path = d / f'{name}.pdf'
    html_body = markdown.markdown(md_path.read_text(), extensions=['extra'])
    html_path = d / '_tmp.html'
    html_path.write_text(style.replace('%s', html_body))
    cmd = f'"{chrome}" --headless --print-to-pdf="{pdf_path}" --no-pdf-header-footer "{html_path.as_uri()}"'
    os.system(cmd)
    html_path.unlink()
    shutil.copy2(pdf_path, dest / pdf_path.name)
    print('OK', pdf_path.name)
