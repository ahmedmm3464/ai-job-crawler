"""Simple AI/ML/DL/CV/NLP Job Crawler for FAANG/MAANG/FAANG+ & popular companies.

Sources crawled live via public JSON endpoints:
  - Greenhouse (Databricks, Stripe, Airbnb, Scale AI, Anthropic, Cohere, etc.)
  - Ashby (OpenAI, Perplexity, Cursor, Runway, etc.)
  - Lever (Palantir, Spotify, etc.)
  - Amazon Jobs public JSON API

Outputs:
  - output/jobs.csv
  - output/jobs.json
  - output/jobs.html  (interactive searchable dashboard)
"""

from __future__ import annotations

import csv
import html
import json
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

import urllib.error
import urllib.parse
import urllib.request

import config

OUTPUT_DIR = Path(__file__).parent / "output"


@dataclass
class Job:
    company: str
    title: str
    location: str
    domains: str
    levels: str
    source: str
    url: str
    updated_at: str = ""
    description_snippet: str = ""
    role_tags: str = ""
    degrees: str = ""
    updated_at_iso: str = ""


def _clean_text(text: str | None) -> str:
    if not text:
        return ""
    text = html.unescape(text)
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def match_domains(title: str, description: str = "") -> list[str]:
    """Return matching domain tags (AIML, ML, DL, CV, NLP)."""
    title_l = title.lower()
    desc_l = description[:1500].lower()
    matched = []
    for domain, keywords in config.DOMAIN_KEYWORDS.items():
        if any(kw in title_l for kw in keywords):
            matched.append(domain)
        elif domain in ("AIML", "ML", "DL", "CV", "NLP") and any(
            kw in desc_l for kw in keywords
        ):
            # Only match via description if title already looks technical/engineering/research
            if any(
                role in title_l
                for role in ("engineer", "scientist", "research", "intern", "developer", "analyst", "ml", "ai")
            ):
                matched.append(domain)
    return matched


def is_excluded_senior(title: str) -> bool:
    title_l = f" {title.lower()} "
    return any(kw in title_l for kw in config.EXCLUDE_TITLE_KEYWORDS)


def detect_levels(title: str, description: str = "") -> list[str]:
    """Detect Junior / Mid-Level / Master's level tags."""
    title_l = f" {title.lower()} "
    desc_l = f" {description[:2500].lower()} "
    levels = []
    for level, keywords in config.LEVEL_KEYWORDS.items():
        if any(kw in title_l for kw in keywords) or any(kw in desc_l for kw in keywords):
            levels.append(level)
    if not levels and not is_excluded_senior(title):
        # Unspecified non-senior role -> likely mid-level or open to Master's
        levels.append("Unspecified (Non-Senior)")
    return levels


def detect_role_tags(title: str, description: str = "") -> list[str]:
    title_l = f" {title.lower()} "
    desc_l = f" {description[:1200].lower()} "
    tags = []
    for tag, keywords in config.ROLE_TAG_KEYWORDS.items():
        if any(kw in title_l for kw in keywords):
            tags.append(tag)
        elif tag in ("Research", "Engineering", "Data / Science") and any(kw in desc_l for kw in keywords):
            if not tags:
                tags.append(tag)
    return tags or ["Engineering"]


def detect_degrees(title: str, description: str = "") -> list[str]:
    text_l = f" {title.lower()} {description[:2500].lower()} "
    degrees = []
    for deg, keywords in config.DEGREE_KEYWORDS.items():
        if any(kw in text_l for kw in keywords):
            degrees.append(deg)
    return degrees


def evaluate_job(
    company: str,
    title: str,
    location: str,
    url: str,
    source: str,
    description: str = "",
    updated_at: str = "",
    include_unspecified: bool = True,
) -> Job | None:
    if not title or not url:
        return None
    if is_excluded_senior(title):
        return None

    domains = match_domains(title, description)
    if not domains:
        return None

    levels = detect_levels(title, description)
    if not include_unspecified and levels == ["Unspecified (Non-Senior)"]:
        return None

    role_tags = detect_role_tags(title, description)
    degrees = detect_degrees(title, description)

    return Job(
        company=company,
        title=title.strip(),
        location=location.strip() or "Not specified",
        domains=", ".join(domains),
        levels=", ".join(levels),
        source=source,
        url=url.strip(),
        updated_at=updated_at[:10] if updated_at else "",
        description_snippet=description[:1200].strip(),
        role_tags=", ".join(role_tags),
        degrees=", ".join(degrees),
        updated_at_iso=updated_at,
    )


def _get_json(url: str) -> dict | list | None:
    req = urllib.request.Request(url, headers={"User-Agent": config.USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=config.REQUEST_TIMEOUT) as resp:
            if resp.status != 200:
                print(f"  [skip] {url} -> HTTP {resp.status}")
                return None
            return json.loads(resp.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as exc:
        print(f"  [skip] {url} -> HTTP {exc.code}")
        return None
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        print(f"  [err]  {url} -> {exc}")
        return None


def _fetch_greenhouse_one(company: str, slug: str) -> list[Job]:
    url = f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs?content=true"
    print(f"[Greenhouse] {company}...")
    data = _get_json(url)
    if not isinstance(data, dict):
        return []
    found: list[Job] = []
    for item in data.get("jobs", []):
        loc = (item.get("location") or {}).get("name", "")
        desc = _clean_text(item.get("content"))
        job = evaluate_job(
            company=company,
            title=item.get("title", ""),
            location=loc,
            url=item.get("absolute_url", ""),
            source="Greenhouse",
            description=desc,
            updated_at=item.get("updated_at", ""),
        )
        if job:
            found.append(job)
    return found


def fetch_greenhouse() -> list[Job]:
    jobs: list[Job] = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        futures = [
            ex.submit(_fetch_greenhouse_one, company, slug)
            for company, slug in config.GREENHOUSE_BOARDS.items()
        ]
        for fut in as_completed(futures):
            jobs.extend(fut.result())
    return jobs


def _fetch_ashby_one(company: str, slug: str) -> list[Job]:
    url = f"https://api.ashbyhq.com/posting-api/job-board/{slug}"
    print(f"[Ashby]      {company}...")
    data = _get_json(url)
    if not isinstance(data, dict):
        return []
    found: list[Job] = []
    for item in data.get("jobs", []):
        loc = item.get("location", "")
        desc = _clean_text(item.get("descriptionPlain") or item.get("descriptionHtml"))
        job = evaluate_job(
            company=company,
            title=item.get("title", ""),
            location=loc,
            url=item.get("jobUrl", ""),
            source="Ashby",
            description=desc,
            updated_at=item.get("publishedAt", ""),
        )
        if job:
            found.append(job)
    return found


def fetch_ashby() -> list[Job]:
    jobs: list[Job] = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        futures = [
            ex.submit(_fetch_ashby_one, company, slug)
            for company, slug in config.ASHBY_BOARDS.items()
        ]
        for fut in as_completed(futures):
            jobs.extend(fut.result())
    return jobs


def _fetch_lever_one(company: str, slug: str) -> list[Job]:
    url = f"https://api.lever.co/v0/postings/{slug}?mode=json"
    print(f"[Lever]      {company}...")
    data = _get_json(url)
    if not isinstance(data, list):
        return []
    found: list[Job] = []
    for item in data:
        cats = item.get("categories") or {}
        loc = cats.get("location", "")
        desc = _clean_text(item.get("descriptionPlain") or item.get("description"))
        created = ""
        if item.get("createdAt"):
            try:
                dt = datetime.fromtimestamp(item["createdAt"] / 1000, tz=timezone.utc)
                created = dt.strftime("%Y-%m-%dT%H:%M:%SZ")
            except (ValueError, TypeError):
                created = ""
        job = evaluate_job(
            company=company,
            title=item.get("text", ""),
            location=loc,
            url=item.get("hostedUrl", ""),
            source="Lever",
            description=desc,
            updated_at=created,
        )
        if job:
            found.append(job)
    return found


def fetch_lever() -> list[Job]:
    jobs: list[Job] = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        futures = [
            ex.submit(_fetch_lever_one, company, slug)
            for company, slug in config.LEVER_BOARDS.items()
        ]
        for fut in as_completed(futures):
            jobs.extend(fut.result())
    return jobs


def fetch_amazon(per_query: int = 25) -> list[Job]:
    jobs: list[Job] = []
    for query in config.AMAZON_QUERIES:
        url = (
            "https://www.amazon.jobs/en/search.json"
            f"?base_query={urllib.parse.quote(query)}&result_limit={per_query}&sort=recent"
        )
        print(f"[Amazon]     query='{query}'...")
        data = _get_json(url)
        if not isinstance(data, dict):
            continue
        for item in data.get("jobs", []):
            job_path = item.get("job_path", "")
            job_url = f"https://www.amazon.jobs{job_path}" if job_path else ""
            desc = _clean_text(
                f"{item.get('basic_qualifications', '')} {item.get('preferred_qualifications', '')}"
            )
            job = evaluate_job(
                company="Amazon",
                title=item.get("title", ""),
                location=item.get("normalized_location") or item.get("location", ""),
                url=job_url,
                source="Amazon Jobs",
                description=desc,
                updated_at=item.get("posted_date", ""),
            )
            if job:
                jobs.append(job)
    return jobs


def deduplicate(jobs: Iterable[Job]) -> list[Job]:
    seen: set[str] = set()
    unique: list[Job] = []
    for job in jobs:
        key = job.url.lower().split("?")[0]
        if key not in seen:
            seen.add(key)
            unique.append(job)
    return unique


def save_csv(jobs: list[Job], path: Path) -> None:
    fields = [
        "company", "title", "location", "domains", "levels",
        "role_tags", "degrees", "source", "updated_at", "url",
    ]
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for job in jobs:
            writer.writerow(asdict(job))


def save_json(jobs: list[Job], path: Path) -> None:
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_jobs": len(jobs),
        "direct_faang_links": config.DIRECT_FAANG_SEARCH_LINKS,
        "jobs": [asdict(j) for j in jobs],
    }
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def save_html(jobs: list[Job], path: Path) -> None:
    links_html = "".join(
        f'<a class="chip" href="{html.escape(l["url"])}" target="_blank" rel="noopener">'
        f'{html.escape(l["company"])} <small>({html.escape(l["note"])})</small></a>'
        for l in config.DIRECT_FAANG_SEARCH_LINKS
    )
    rows_html = "\n".join(
        f"<tr>"
        f"<td><strong>{html.escape(j.company)}</strong></td>"
        f'<td><a href="{html.escape(j.url)}" target="_blank" rel="noopener">{html.escape(j.title)}</a></td>'
        f"<td>{html.escape(j.domains)}</td>"
        f"<td>{html.escape(j.levels)}</td>"
        f"<td>{html.escape(j.location)}</td>"
        f"<td>{html.escape(j.updated_at or '-')}</td>"
        f"</tr>"
        for j in jobs
    )
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>AI/ML Job Crawler Results ({len(jobs)} jobs)</title>
<style>
  body {{ font-family: system-ui, -apple-system, sans-serif; margin: 24px; background: #0f172a; color: #e2e8f0; }}
  h1 {{ margin-bottom: 4px; }}
  .meta {{ color: #94a3b8; margin-bottom: 16px; }}
  .links {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 20px; }}
  .chip {{ background: #1e293b; color: #38bdf8; padding: 6px 12px; border-radius: 999px; text-decoration: none; border: 1px solid #334155; font-size: 13px; }}
  .chip:hover {{ background: #334155; }}
  .chip small {{ color: #94a3b8; }}
  input {{ width: 100%; max-width: 420px; padding: 10px 12px; border-radius: 8px; border: 1px solid #334155; background: #1e293b; color: #f8fafc; margin-bottom: 16px; font-size: 14px; }}
  table {{ width: 100%; border-collapse: collapse; background: #1e293b; border-radius: 10px; overflow: hidden; }}
  th, td {{ padding: 10px 12px; text-align: left; border-bottom: 1px solid #334155; font-size: 14px; }}
  th {{ background: #0b1220; color: #94a3b8; position: sticky; top: 0; }}
  tr:hover {{ background: #26354d; }}
  a {{ color: #60a5fa; text-decoration: none; }}
  a:hover {{ text-decoration: underline; }}
</style>
</head>
<body>
  <h1>AI / ML / DL / CV / NLP Jobs</h1>
  <div class="meta">Total matched: {len(jobs)} jobs · Generated: {datetime.now().strftime("%Y-%m-%d %H:%M")}</div>
  <div class="links">{links_html}</div>
  <input id="q" type="text" placeholder="Filter by company, title, domain (CV, NLP, ML, DL), level, location..." onkeyup="filterTable()">
  <table id="jobs">
    <thead>
      <tr><th>Company</th><th>Title</th><th>Domains</th><th>Levels</th><th>Location</th><th>Updated</th></tr>
    </thead>
    <tbody>{rows_html}</tbody>
  </table>
  <script>
    function filterTable() {{
      const q = document.getElementById('q').value.toLowerCase();
      for (const row of document.querySelectorAll('#jobs tbody tr')) {{
        row.style.display = row.innerText.toLowerCase().includes(q) ? '' : 'none';
      }}
    }}
  </script>
</body>
</html>"""
    path.write_text(page, encoding="utf-8")


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    all_jobs: list[Job] = []
    all_jobs.extend(fetch_greenhouse())
    all_jobs.extend(fetch_ashby())
    all_jobs.extend(fetch_lever())
    all_jobs.extend(fetch_amazon())

    unique_jobs = deduplicate(all_jobs)
    unique_jobs.sort(key=lambda j: (j.company.lower(), j.title.lower()))

    save_csv(unique_jobs, OUTPUT_DIR / "jobs.csv")
    save_json(unique_jobs, OUTPUT_DIR / "jobs.json")
    save_html(unique_jobs, OUTPUT_DIR / "jobs.html")

    print(f"\nDone! Found {len(unique_jobs)} unique AI/ML/DL/CV/NLP jobs.")
    print(f"Saved to:\n  - {OUTPUT_DIR / 'jobs.csv'}\n  - {OUTPUT_DIR / 'jobs.json'}\n  - {OUTPUT_DIR / 'jobs.html'}")


if __name__ == "__main__":
    main()
