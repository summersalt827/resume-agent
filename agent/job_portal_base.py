"""Extensible job portal framework — base class + portal registry.

To add a new portal:
1. Create portals/<name>.json config
2. Or subclass PortalBase for complex scrapers
"""

import json
import subprocess
import re
from pathlib import Path
from abc import ABC, abstractmethod
from dataclasses import dataclass, field

PORTALS_DIR = Path(__file__).resolve().parent.parent / "portals"


@dataclass
class JobResult:
    """Normalized job listing."""
    company: str = ""
    position: str = ""
    location: str = ""
    salary: str = ""
    url: str = ""
    requirements: str = ""
    source: str = ""  # portal name


class PortalBase(ABC):
    """Base class for job portal scrapers."""

    name: str = "base"
    label: str = "Base Portal"

    @abstractmethod
    def search(self, keywords: str, location: str = "", limit: int = 10) -> list[JobResult]:
        """Search for jobs and return normalized results."""
        ...

    def _fetch_url(self, url: str) -> str:
        """Fetch URL content via curl."""
        try:
            result = subprocess.run(
                ["curl", "-s", "-L", "--max-time", "15", "-A", "Mozilla/5.0", url],
                capture_output=True, text=True, timeout=20,
            )
            return result.stdout if result.returncode == 0 else ""
        except Exception:
            return ""


class ConfigPortal(PortalBase):
    """Portal driven by a JSON config file (simple search-and-parse)."""

    def __init__(self, config_path: Path):
        config = json.loads(config_path.read_text(encoding="utf-8"))
        self.name = config.get("name", config_path.stem)
        self.label = config.get("label", self.name)
        self._config = config

    def search(self, keywords: str, location: str = "", limit: int = 10) -> list[JobResult]:
        cfg = self._config
        url_template = cfg.get("search_url", "")
        url = url_template.replace("{keywords}", keywords).replace("{location}", location)
        html = self._fetch_url(url)
        if not html:
            return []

        results = []
        # Extract via regex patterns defined in config
        job_pattern = cfg.get("job_pattern", r'<div class="job-card">(.*?)</div>')
        for match in re.finditer(job_pattern, html, re.DOTALL):
            if len(results) >= limit:
                break
            block = match.group(1) if match.lastindex else match.group(0)

            def _extract(pattern_key: str) -> str:
                pat = cfg.get("field_patterns", {}).get(pattern_key, "")
                if pat:
                    m = re.search(pat, block, re.DOTALL)
                    return m.group(1).strip() if m else ""
                return ""

            results.append(JobResult(
                company=_extract("company"),
                position=_extract("position"),
                location=_extract("location") or location,
                salary=_extract("salary"),
                url=_extract("url"),
                source=self.name,
            ))
        return results


def load_portals() -> list[PortalBase]:
    """Load all registered portals from portals/ directory."""
    portals: list[PortalBase] = []
    if not PORTALS_DIR.exists():
        return portals
    for f in sorted(PORTALS_DIR.glob("*.json")):
        try:
            portals.append(ConfigPortal(f))
        except Exception:
            pass
    return portals


def register_portal_config(name: str, label: str, search_url: str, job_pattern: str, field_patterns: dict):
    """Create a new portal config file."""
    config = {
        "name": name,
        "label": label,
        "search_url": search_url,
        "job_pattern": job_pattern,
        "field_patterns": field_patterns,
    }
    PORTALS_DIR.mkdir(parents=True, exist_ok=True)
    path = PORTALS_DIR / f"{name}.json"
    path.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


# ── Built-in portals ───────────────────────────────────────────

class LinkedInPortal(PortalBase):
    name = "linkedin"
    label = "LinkedIn Jobs"

    def search(self, keywords: str, location: str = "", limit: int = 10) -> list[JobResult]:
        url = f"https://www.linkedin.com/jobs/search/?keywords={keywords}&location={location}"
        html = self._fetch_url(url)
        if not html:
            return []
        results = []
        for match in re.finditer(r'"title":"([^"]+)".*?"companyName":"([^"]+)".*?"formattedLocation":"([^"]+)".*?"externalUrl":"([^"]+)"', html):
            if len(results) >= limit:
                break
            results.append(JobResult(
                position=match.group(1),
                company=match.group(2),
                location=match.group(3),
                url=match.group(4),
                source="linkedin",
            ))
        return results
