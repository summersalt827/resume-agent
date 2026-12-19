"""Resume Agent web demo — zero-install ATS check + optional AI match score.

Static site (website/) + two JSON endpoints, stdlib only, port 8787.
ATS check is pure-local (no LLM, no API key) so anyone can try it.
"""
from __future__ import annotations

import json
import mimetypes
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEBSITE = ROOT / "website"
sys.path.insert(0, str(ROOT))

from agent.ats_check import extract_keywords, hit_table  # noqa: E402

PORT = 8787


def _text_of(msg) -> str:
    """Join text blocks (claude-sonnet-4-6 may return thinking blocks first)."""
    return "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")


def _parse_json(text: str):
    t = text.strip()
    if t.startswith("```"):
        lines = t.splitlines()
        t = "\n".join(l for l in lines if not l.strip().startswith("```"))
    s, e = t.find("{"), t.rfind("}")
    if s == -1 or e <= s:
        raise ValueError("no json object in model output")
    return json.loads(t[s:e + 1])


def mock_interview(jd_text: str, resume_text: str):
    """JD-weighted mock interview: 3 scenario questions + follow-ups + answer bar."""
    import anthropic

    client = anthropic.Anthropic()
    system = (
        "You are an interview coach. Generate a mock interview for a candidate "
        "based on the JD and their resume. Rules: 3 compound scenario questions, "
        "weights mirror the JD (core responsibilities ~50%, transferable ~30%, "
        "other ~20%). Every question is wrapped in a scenario with conflict. "
        "After each question, add one follow-up that targets the weakest part "
        "of a typical first answer. Reply in strict JSON: "
        "{\"questions\": [{\"q\": \"...\", \"followup\": \"...\", \"strong_answer_needs\": \"...\"}]}"
    )
    msg = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=2000,
        thinking={"type": "disabled"},
        system=system,
        messages=[{
            "role": "user",
            "content": f"JD:\n{jd_text[:5000]}\n\nRESUME:\n{resume_text[:5000]}",
        }],
    )
    return _parse_json(_text_of(msg))


def llm_score(jd_text: str, resume_text: str):
    """6-dimension match score via Anthropic API (same rubric as agent/matcher)."""
    import anthropic

    client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from env
    rubric = (
        "Score this resume against the JD on 6 dimensions (industry match, "
        "function match, hard requirements, years of experience, "
        "language/region, skills/tools). Each 0-2 points, total 0-10. "
        "Reply in strict JSON: {\"scores\": {\"industry\": n, \"function\": n, "
        "\"hard_reqs\": n, \"years\": n, \"language\": n, \"skills\": n}, "
        "\"total\": n, \"verdict\": \"apply-first|applyable|borderline|skip\", "
        "\"one_line\": \"...\"}"
    )
    msg = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1000,
        thinking={"type": "disabled"},
        system=rubric,
        messages=[{
            "role": "user",
            "content": f"JD:\n{jd_text[:6000]}\n\nRESUME:\n{resume_text[:6000]}",
        }],
    )
    return _parse_json(_text_of(msg))


class Handler(BaseHTTPRequestHandler):
    server_version = "ResumeAgentDemo/1.0"

    def log_message(self, fmt, *args):
        pass

    def _json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _static(self):
        path = self.path.split("?")[0]
        if path == "/":
            path = "/index.html"
        fp = (WEBSITE / path.lstrip("/")).resolve()
        if not str(fp).startswith(str(WEBSITE)) or not fp.is_file():
            self._json({"error": "not found"}, 404)
            return
        ctype = mimetypes.guess_type(str(fp))[0] or "application/octet-stream"
        body = fp.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _payload(self):
        n = int(self.headers.get("Content-Length", 0) or 0)
        if n <= 0 or n > 200_000:
            return {}
        try:
            return json.loads(self.rfile.read(n))
        except Exception:
            return {}

    def do_GET(self):
        self._static()

    def do_POST(self):
        if self.path == "/api/ats":
            p = self._payload()
            jd = (p.get("jd") or "").strip()
            resume = (p.get("resume") or "").strip()
            if not jd or not resume:
                self._json({"error": "both jd and resume required"}, 400)
                return
            rows, hits = hit_table(jd, resume)
            total = len(rows)
            cov = round(hits / total * 100) if total else 0
            self._json({
                "coverage": f"{hits}/{total} ({cov}%)",
                "hits": hits,
                "total": total,
                "rows": [
                    {"keyword": kw, "weight": w, "count": n, "hit": n > 0, "location": loc}
                    for kw, w, n, loc in rows
                ],
                "missing": [kw for kw, _, n, _ in rows if n == 0],
            })
        elif self.path == "/api/mockinterview":
            p = self._payload()
            jd = (p.get("jd") or "").strip()
            resume = (p.get("resume") or "").strip()
            if not jd or not resume:
                self._json({"error": "both jd and resume required"}, 400)
                return
            try:
                self._json(mock_interview(jd, resume))
            except Exception as e:
                self._json({"error": f"mock interview unavailable: {e.__class__.__name__}"}, 503)
        elif self.path == "/api/score":
            p = self._payload()
            jd = (p.get("jd") or "").strip()
            resume = (p.get("resume") or "").strip()
            if not jd or not resume:
                self._json({"error": "both jd and resume required"}, 400)
                return
            try:
                self._json(llm_score(jd, resume))
            except Exception as e:
                self._json({"error": f"ai scoring unavailable: {e.__class__.__name__}"}, 503)
        else:
            self._json({"error": "not found"}, 404)


if __name__ == "__main__":
    print(f"Serving {WEBSITE} on :{PORT}")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
