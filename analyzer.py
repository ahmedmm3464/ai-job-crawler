"""Categorize crawled AI/ML jobs and extract the most common skills to learn per category."""

from __future__ import annotations

from collections import Counter

import config
import matcher


def analyze_jobs_by_category(jobs: list[dict], group_by: str = "domain") -> dict[str, dict]:
    """Group jobs by domain or level and compute top shared skills per group.

    Returns a dict: {
        category_name: {
            "count": int,
            "top_companies": list[tuple[str, int]],
            "top_skills": list[dict],  # {"skill": str, "count": int, "pct": float}
            "levels": dict[str, int],
        }
    }
    """
    if group_by == "level":
        allowed = ["Junior", "Mid-Level", "Master's", "Unspecified (Non-Senior)"]
        field = "levels"
    else:
        allowed = list(config.DOMAIN_KEYWORDS.keys())
        field = "domains"

    buckets: dict[str, list[dict]] = {name: [] for name in allowed}

    for job in jobs:
        tags = [t.strip() for t in str(job.get(field, "")).split(",") if t.strip()]
        for tag in tags:
            if tag in buckets:
                buckets[tag].append(job)

    results: dict[str, dict] = {}
    for cat, cat_jobs in buckets.items():
        if not cat_jobs:
            continue
        skill_counter: Counter[str] = Counter()
        company_counter: Counter[str] = Counter()
        level_counter: Counter[str] = Counter()

        for job in cat_jobs:
            company = str(job.get("company", "")).strip()
            if company:
                company_counter[company] += 1
            for lv in str(job.get("levels", "")).split(","):
                lv = lv.strip()
                if lv:
                    level_counter[lv] += 1

            text_l = " ".join([
                str(job.get("title", "")),
                str(job.get("domains", "")),
                str(job.get("description_snippet", "")),
            ]).lower()
            found_skills = matcher._extract_skills(text_l)
            for sk in found_skills:
                skill_counter[sk] += 1

        total = len(cat_jobs)
        top_skills = [
            {"skill": sk, "count": cnt, "pct": round((cnt / total) * 100, 1)}
            for sk, cnt in skill_counter.most_common(15)
        ]

        results[cat] = {
            "count": total,
            "top_companies": company_counter.most_common(6),
            "top_skills": top_skills,
            "levels": dict(level_counter.most_common()),
        }

    return results


def overall_top_skills(jobs: list[dict], limit: int = 20) -> list[dict]:
    """Return the most common skills across all crawled jobs."""
    if not jobs:
        return []
    counter: Counter[str] = Counter()
    for job in jobs:
        text_l = " ".join([
            str(job.get("title", "")),
            str(job.get("domains", "")),
            str(job.get("description_snippet", "")),
        ]).lower()
        for sk in matcher._extract_skills(text_l):
            counter[sk] += 1
    total = len(jobs)
    return [
        {"skill": sk, "count": cnt, "pct": round((cnt / total) * 100, 1)}
        for sk, cnt in counter.most_common(limit)
    ]


def compute_hiring_analytics(jobs: list[dict]) -> dict:
    """Compute real hiring demand & share analytics from crawled jobs."""
    total = len(jobs)
    if total == 0:
        return {
            "total": 0,
            "by_domain": [],
            "by_role": [],
            "by_level": [],
            "by_company": [],
            "by_date": [],
            "new_24h": 0,
        }

    domain_c: Counter[str] = Counter()
    role_c: Counter[str] = Counter()
    level_c: Counter[str] = Counter()
    company_c: Counter[str] = Counter()
    date_c: Counter[str] = Counter()
    new_24h = 0

    for job in jobs:
        if job.get("is_last_24h"):
            new_24h += 1
        comp = str(job.get("company", "")).strip()
        if comp:
            company_c[comp] += 1
        d_str = str(job.get("updated_at", "")).strip()
        if len(d_str) == 10 and d_str[4] == "-":
            date_c[d_str] += 1
        for d in str(job.get("domains", "")).split(","):
            d = d.strip()
            if d:
                domain_c[d] += 1
        for r in str(job.get("role_tags", "")).split(","):
            r = r.strip()
            if r:
                role_c[r] += 1
        for lv in str(job.get("levels", "")).split(","):
            lv = lv.strip()
            if lv:
                level_c[lv] += 1

    def _to_rows(counter: Counter[str], label: str, limit: int | None = None) -> list[dict]:
        items = counter.most_common(limit) if limit else counter.most_common()
        return [
            {label: k, "Open Roles": v, "Hiring Share %": round((v / total) * 100, 1)}
            for k, v in items
        ]

    date_rows = [
        {"Date": d, "Jobs Updated": c}
        for d, c in sorted(date_c.items())[-21:]
    ]

    return {
        "total": total,
        "new_24h": new_24h,
        "by_domain": _to_rows(domain_c, "Domain"),
        "by_role": _to_rows(role_c, "Role Track"),
        "by_level": _to_rows(level_c, "Level"),
        "by_company": _to_rows(company_c, "Company", limit=15),
        "by_date": date_rows,
    }
