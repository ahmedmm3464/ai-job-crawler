"""Modern Streamlit UI for the AI/ML/DL/CV/NLP Job Crawler + CV Matcher."""

from __future__ import annotations

import html
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import streamlit as st

import config
import crawler
import matcher
import analyzer
import scholarships

DATA_PATH = Path(__file__).parent / "output" / "jobs.json"
SCHOLARSHIPS_PATH = Path(__file__).parent / "output" / "scholarships.json"

st.set_page_config(
    page_title="AI / ML Job Radar",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
  .stApp {
    background: linear-gradient(180deg, #0b1120 0%, #0f172a 100%);
    color: #e2e8f0;
  }
  .hero {
    background: linear-gradient(135deg, rgba(56,189,248,0.16), rgba(139,92,246,0.16));
    border: 1px solid rgba(148,163,184,0.22);
    border-radius: 18px;
    padding: 24px 28px;
    margin-bottom: 18px;
  }
  .hero h1 {
    margin: 0 0 6px 0;
    font-size: 2rem;
    font-weight: 800;
    background: linear-gradient(90deg, #38bdf8, #a78bfa);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }
  .hero p {
    margin: 0;
    color: #cbd5e1;
    font-size: 0.98rem;
  }
  .kpi-row {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
    gap: 12px;
    margin-bottom: 18px;
  }
  .kpi-card {
    background: rgba(30,41,59,0.85);
    border: 1px solid rgba(148,163,184,0.18);
    border-radius: 14px;
    padding: 14px 18px;
  }
  .kpi-label { color: #94a3b8; font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.05em; }
  .kpi-value { color: #f8fafc; font-size: 1.7rem; font-weight: 700; margin-top: 2px; }
  .job-card {
    background: rgba(30,41,59,0.78);
    border: 1px solid rgba(148,163,184,0.18);
    border-radius: 14px;
    padding: 16px 18px;
    margin-bottom: 12px;
    transition: border-color 0.2s ease, transform 0.15s ease;
  }
  .job-card:hover {
    border-color: rgba(56,189,248,0.55);
  }
  .job-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 12px;
  }
  .job-company {
    font-size: 0.82rem;
    font-weight: 600;
    color: #38bdf8;
    text-transform: uppercase;
    letter-spacing: 0.04em;
  }
  .job-title {
    font-size: 1.08rem;
    font-weight: 700;
    color: #f8fafc;
    margin: 2px 0 6px 0;
  }
  .job-meta {
    color: #94a3b8;
    font-size: 0.84rem;
    margin-bottom: 8px;
  }
  .badge {
    display: inline-block;
    padding: 3px 9px;
    border-radius: 999px;
    font-size: 0.73rem;
    font-weight: 600;
    margin: 2px 5px 2px 0;
    border: 1px solid rgba(255,255,255,0.12);
  }
  .b-domain { background: rgba(56,189,248,0.16); color: #7dd3fc; border-color: rgba(56,189,248,0.35); }
  .b-level  { background: rgba(167,139,250,0.16); color: #c4b5fd; border-color: rgba(167,139,250,0.35); }
  .b-skill  { background: rgba(16,185,129,0.15); color: #6ee7b7; border-color: rgba(16,185,129,0.35); }
  .b-role   { background: rgba(251,146,60,0.16); color: #fdba74; border-color: rgba(251,146,60,0.38); }
  .b-degree { background: rgba(244,114,182,0.16); color: #f9a8d4; border-color: rgba(244,114,182,0.38); }
  .b-new24  { background: rgba(34,197,94,0.22); color: #4ade80; border-color: rgba(34,197,94,0.5); font-weight: 800; }
  .score-pill {
    padding: 5px 12px;
    border-radius: 999px;
    font-size: 0.86rem;
    font-weight: 800;
    white-space: nowrap;
  }
  .score-hi  { background: rgba(16,185,129,0.22); color: #34d399; border: 1px solid rgba(16,185,129,0.45); }
  .score-mid { background: rgba(250,204,21,0.18); color: #fde047; border: 1px solid rgba(250,204,21,0.4); }
  .score-low { background: rgba(148,163,184,0.18); color: #cbd5e1; border: 1px solid rgba(148,163,184,0.35); }
  .apply-btn {
    display: inline-block;
    margin-top: 8px;
    padding: 6px 14px;
    border-radius: 8px;
    background: linear-gradient(90deg, #0284c7, #6366f1);
    color: #ffffff !important;
    text-decoration: none !important;
    font-size: 0.82rem;
    font-weight: 600;
  }
  .apply-btn:hover { opacity: 0.9; }
</style>
"""


def _parse_job_dt(job: dict) -> datetime | None:
    raw = str(job.get("updated_at_iso") or job.get("updated_at") or "").strip()
    if not raw:
        return None
    try:
        dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        pass
    for fmt in ("%Y-%m-%d", "%B %d, %Y", "%b %d, %Y"):
        try:
            return datetime.strptime(raw[:20].strip(), fmt).replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    return None


def enrich_job(job: dict) -> dict:
    """Ensure role_tags, degrees, and is_last_24h exist even on older jobs.json files."""
    item = dict(job)
    title = str(item.get("title", ""))
    desc = str(item.get("description_snippet", ""))
    if not item.get("role_tags"):
        item["role_tags"] = ", ".join(crawler.detect_role_tags(title, desc))
    if not item.get("degrees"):
        item["degrees"] = ", ".join(crawler.detect_degrees(title, desc))
    dt = _parse_job_dt(item)
    if dt is not None:
        age_hours = (datetime.now(timezone.utc) - dt).total_seconds() / 3600.0
        item["is_last_24h"] = age_hours <= 30.0  # small timezone buffer around 24h
    else:
        item["is_last_24h"] = False
    return item


def load_jobs_data() -> tuple[list[dict], str]:
    if not DATA_PATH.exists():
        return [], ""
    try:
        payload = json.loads(DATA_PATH.read_text(encoding="utf-8"))
        raw_jobs = payload.get("jobs", [])
        return [enrich_job(j) for j in raw_jobs], payload.get("generated_at", "")
    except (json.JSONDecodeError, OSError):
        return [], ""


def format_timestamp(iso_str: str) -> str:
    if not iso_str:
        return "Not crawled yet"
    try:
        dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        return dt.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    except ValueError:
        return iso_str


def render_kpis(df: pd.DataFrame) -> None:
    total = len(df)
    companies = df["company"].nunique() if not df.empty else 0
    juniors = int(df["levels"].str.contains("Junior", na=False).sum()) if not df.empty else 0
    masters = int(df["levels"].str.contains("Master", na=False).sum()) if not df.empty else 0
    st.markdown(
        f"""
        <div class="kpi-row">
          <div class="kpi-card"><div class="kpi-label">Matching Jobs</div><div class="kpi-value">{total}</div></div>
          <div class="kpi-card"><div class="kpi-label">Companies</div><div class="kpi-value">{companies}</div></div>
          <div class="kpi-card"><div class="kpi-label">Junior / New Grad</div><div class="kpi-value">{juniors}</div></div>
          <div class="kpi-card"><div class="kpi-label">Master's / Intern</div><div class="kpi-value">{masters}</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _badges(csv_text: str, css_class: str, limit: int = 6) -> str:
    if not csv_text or csv_text == "-":
        return ""
    items = [i.strip() for i in str(csv_text).split(",") if i.strip()][:limit]
    return "".join(f'<span class="badge {css_class}">{html.escape(i)}</span>' for i in items)


def render_job_card(job: dict, show_score: bool = False) -> None:
    company = html.escape(str(job.get("company", "")))
    title = html.escape(str(job.get("title", "")))
    location = html.escape(str(job.get("location", "Not specified")))
    updated = html.escape(str(job.get("updated_at") or "Recent"))
    url = html.escape(str(job.get("url", "#")))
    source = html.escape(str(job.get("source", "")))

    domain_badges = _badges(job.get("domains", ""), "b-domain")
    role_badges = _badges(job.get("role_tags", ""), "b-role")
    degree_badges = _badges(job.get("degrees", ""), "b-degree")
    level_badges = _badges(job.get("levels", ""), "b-level")
    skill_badges = _badges(job.get("matched_skills", ""), "b-skill", limit=8) if show_score else ""
    new_badge = '<span class="badge b-new24">NEW · 24h</span>' if job.get("is_last_24h") else ""

    score_html = ""
    if show_score:
        score = int(job.get("match_score", 0))
        s_cls = "score-hi" if score >= 70 else ("score-mid" if score >= 45 else "score-low")
        score_html = f'<div class="score-pill {s_cls}">{score}% Match</div>'

    skills_row = f'<div style="margin-top:4px;">{skill_badges}</div>' if skill_badges else ""

    st.markdown(
        f"""
        <div class="job-card">
          <div class="job-header">
            <div>
              <div class="job-company">{company} · {source} &nbsp;{new_badge}</div>
              <div class="job-title">{title}</div>
              <div class="job-meta">📍 {location} &nbsp;·&nbsp; 🕒 {updated}</div>
            </div>
            {score_html}
          </div>
          <div>{role_badges}{degree_badges}{domain_badges}{level_badges}</div>
          {skills_row}
          <a class="apply-btn" href="{url}" target="_blank" rel="noopener">Open & Apply ↗</a>
        </div>
        """,
        unsafe_allow_html=True,
    )


def apply_filters(jobs: list[dict], filters: dict) -> list[dict]:
    out = jobs
    if filters.get("only_24h"):
        out = [j for j in out if j.get("is_last_24h")]
    if filters.get("only_bs_ms"):
        out = [
            j for j in out
            if any(d in str(j.get("degrees", "")) for d in ("Bachelor's", "Master's"))
        ]
    if filters.get("role_tags"):
        out = [
            j for j in out
            if any(t in str(j.get("role_tags", "")).split(", ") for t in filters["role_tags"])
        ]
    if filters.get("degrees"):
        out = [
            j for j in out
            if any(d in str(j.get("degrees", "")).split(", ") for d in filters["degrees"])
        ]
    if filters.get("search_q"):
        q = filters["search_q"].lower()
        out = [
            j for j in out
            if q in str(j.get("title", "")).lower()
            or q in str(j.get("company", "")).lower()
            or q in str(j.get("domains", "")).lower()
            or q in str(j.get("role_tags", "")).lower()
        ]
    if filters.get("domains"):
        out = [
            j for j in out
            if any(dom in str(j.get("domains", "")).split(", ") for dom in filters["domains"])
        ]
    if filters.get("levels"):
        out = [
            j for j in out
            if any(lv in str(j.get("levels", "")).split(", ") for lv in filters["levels"])
        ]
    if filters.get("companies"):
        out = [j for j in out if j.get("company") in filters["companies"]]
    if filters.get("location_q"):
        loc_q = filters["location_q"].lower()
        out = [j for j in out if loc_q in str(j.get("location", "")).lower()]
    return out


def sort_jobs(jobs: list[dict], sort_by: str) -> list[dict]:
    """Sort jobs by date (newest/oldest), company, or title."""
    def _ts(job: dict) -> float:
        dt = _parse_job_dt(job)
        return dt.timestamp() if dt is not None else 0.0

    if sort_by == "Newest → Oldest":
        return sorted(jobs, key=lambda j: (_ts(j), str(j.get("updated_at", "")), str(j.get("company", "")).lower()), reverse=True)
    if sort_by == "Oldest → Newest":
        return sorted(jobs, key=lambda j: (_ts(j) if _ts(j) > 0 else float("inf"), str(j.get("updated_at", "9999")), str(j.get("company", "")).lower()))
    if sort_by == "Company (A–Z)":
        return sorted(jobs, key=lambda j: (str(j.get("company", "")).lower(), str(j.get("title", "")).lower()))
    if sort_by == "Title (A–Z)":
        return sorted(jobs, key=lambda j: (str(j.get("title", "")).lower(), str(j.get("company", "")).lower()))
    return jobs


def render_browse_tab(jobs: list[dict], filters: dict) -> None:
    filtered = apply_filters(jobs, filters)
    filtered = sort_jobs(filtered, filters.get("sort_by", "Newest → Oldest"))
    df = pd.DataFrame(filtered)
    if df.empty:
        render_kpis(df)
        st.info("No jobs match the current filters. Try turning off **Last 24h** or widening the tags.")
        return

    render_kpis(df)

    c1, c2 = st.columns([3, 1])
    with c1:
        view_mode = st.radio("View", ["Cards", "Table"], horizontal=True, label_visibility="collapsed")
    with c2:
        display_cols = ["company", "title", "role_tags", "degrees", "domains", "levels", "location", "updated_at", "url"]
        st.download_button(
            "Download CSV",
            data=df[display_cols].to_csv(index=False).encode("utf-8-sig"),
            file_name="ai_ml_jobs_filtered.csv",
            mime="text/csv",
            use_container_width=True,
        )

    if view_mode == "Cards":
        max_cards = st.slider("Cards to show", 10, min(150, max(10, len(df))), min(30, len(df)), step=10)
        for record in df.head(max_cards).to_dict(orient="records"):
            render_job_card(record, show_score=False)
    else:
        st.dataframe(
            df[display_cols],
            use_container_width=True,
            hide_index=True,
            column_config={
                "company": st.column_config.TextColumn("Company", width="small"),
                "title": st.column_config.TextColumn("Title", width="large"),
                "role_tags": st.column_config.TextColumn("Role Tags", width="small"),
                "degrees": st.column_config.TextColumn("Degree", width="small"),
                "domains": st.column_config.TextColumn("Domains", width="small"),
                "levels": st.column_config.TextColumn("Levels", width="medium"),
                "location": st.column_config.TextColumn("Location", width="medium"),
                "updated_at": st.column_config.TextColumn("Updated", width="small"),
                "url": st.column_config.LinkColumn("Apply", display_text="Open Job"),
            },
        )


def render_last_24h_tab(jobs: list[dict], filters: dict) -> None:
    st.subheader("⚡ Last 24 Hours — Bachelor's & Master's Only")
    st.caption(
        "Fresh AI/ML/DL/CV/NLP openings updated in the last 24 hours that mention **Bachelor's** or **Master's** "
        "qualifications (tagged as **Research**, **Engineering**, **Data / Science**, **Intern**, or **New Grad**)."
    )
    strict_filters = dict(filters)
    strict_filters["only_24h"] = True
    strict_filters["only_bs_ms"] = True
    fresh = sort_jobs(apply_filters(jobs, strict_filters), filters.get("sort_by", "Newest → Oldest"))
    if not fresh:
        st.info("No Bachelor's/Master's jobs posted in the last 24 hours match your current sidebar filters yet. Check **🔥 Browse Jobs** or click **Run Live Crawl Now**.")
        return

    st.success(f"**{len(fresh)}** fresh Bachelor's/Master's jobs in the last 24 hours!")
    for job in fresh[:50]:
        render_job_card(job, show_score=False)


def render_cv_tab(jobs: list[dict], filters: dict) -> None:
    st.subheader("Upload your CV for instant job recommendations")
    st.caption("Processed **100% locally in memory** — no external API keys, nothing saved.")

    c1, c2 = st.columns([1, 1])
    with c1:
        uploaded = st.file_uploader("Upload CV (PDF, DOCX, or TXT)", type=["pdf", "docx", "txt", "md"])
    with c2:
        pasted = st.text_area(
            "Or paste your CV / skills",
            height=130,
            placeholder="M.Sc. AI, PyTorch, Computer Vision, YOLO, LLMs, RAG, Python, Docker...",
        )

    cv_text = ""
    if uploaded is not None:
        try:
            cv_text = matcher.extract_text_from_upload(uploaded.name, uploaded.getvalue())
        except Exception as exc:  # noqa: BLE001
            st.error(f"Could not read file: {exc}")
            return
    elif pasted.strip():
        cv_text = pasted.strip()

    if not cv_text.strip():
        st.info("Upload your resume or paste your skills above to see ranked job cards.")
        return

    profile = matcher.parse_cv(cv_text)
    st.session_state["cv_skills"] = set(profile.skills)

    st.markdown(
        f"""
        <div class="kpi-row">
          <div class="kpi-card"><div class="kpi-label">Skills Extracted</div><div class="kpi-value">{len(profile.skills)}</div></div>
          <div class="kpi-card"><div class="kpi-label">Detected Domains</div><div class="kpi-value" style="font-size:1.2rem;">{html.escape(", ".join(profile.domains) or "General AI/ML")}</div></div>
          <div class="kpi-card"><div class="kpi-label">Estimated Level</div><div class="kpi-value" style="font-size:1.2rem;">{html.escape(", ".join(profile.levels))}</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if profile.skills:
        skills_html = "".join(f'<span class="badge b-skill">{html.escape(s)}</span>' for s in profile.skills[:30])
        st.markdown(f"<div style='margin-bottom:14px;'>{skills_html}</div>", unsafe_allow_html=True)

    min_score = st.slider("Minimum Match %", 0, 90, 25, 5)
    recs = matcher.recommend_jobs(profile, jobs, min_score=min_score)

    if filters["domains"]:
        recs = [r for r in recs if any(dom in str(r.get("domains", "")).split(", ") for dom in filters["domains"])]
    if filters["levels"]:
        recs = [r for r in recs if any(lv in str(r.get("levels", "")).split(", ") for lv in filters["levels"])]
    if filters["companies"]:
        recs = [r for r in recs if r.get("company") in filters["companies"]]
    if filters["location_q"]:
        loc_q = filters["location_q"].lower()
        recs = [r for r in recs if loc_q in str(r.get("location", "")).lower()]

    if not recs:
        st.warning("No jobs matched above that threshold. Try lowering **Minimum Match %**.")
        return

    top_col, dl_col = st.columns([3, 1])
    with top_col:
        st.success(f"Found **{len(recs)}** recommended jobs for your CV!")
    with dl_col:
        show_cols = ["match_score", "company", "title", "matched_domains", "matched_skills", "levels", "location", "url"]
        st.download_button(
            "Download CSV",
            data=pd.DataFrame(recs)[show_cols].to_csv(index=False).encode("utf-8-sig"),
            file_name="ai_ml_recommended_jobs.csv",
            mime="text/csv",
            use_container_width=True,
        )

    for rec in recs[:40]:
        render_job_card(rec, show_score=True)


def render_roadmap_tab(jobs: list[dict]) -> None:
    st.subheader("Hiring Analytics, Demand Share & Skill Roadmap")
    st.caption(
        "Real **hiring share %** calculated from live open roles (not estimated acceptance rates), "
        "plus the most common skills to learn in each category. Upload your CV to highlight skill gaps!"
    )

    stats = analyzer.compute_hiring_analytics(jobs)
    st.markdown(
        f"""
        <div class="kpi-row">
          <div class="kpi-card"><div class="kpi-label">Total Open Roles</div><div class="kpi-value">{stats["total"]}</div></div>
          <div class="kpi-card"><div class="kpi-label">Updated Last 24h</div><div class="kpi-value">{stats["new_24h"]}</div></div>
          <div class="kpi-card"><div class="kpi-label">Active Companies</div><div class="kpi-value">{len(stats["by_company"])}+</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### Hiring Share by Domain & Role Track")
    a1, a2 = st.columns(2)
    with a1:
        if stats["by_domain"]:
            d_df = pd.DataFrame(stats["by_domain"])
            st.dataframe(
                d_df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Hiring Share %": st.column_config.ProgressColumn(
                        "Hiring Share %", format="%.1f%%", min_value=0, max_value=100
                    )
                },
            )
    with a2:
        if stats["by_role"]:
            r_df = pd.DataFrame(stats["by_role"])
            st.dataframe(
                r_df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Hiring Share %": st.column_config.ProgressColumn(
                        "Hiring Share %", format="%.1f%%", min_value=0, max_value=100
                    )
                },
            )

    a3, a4 = st.columns(2)
    with a3:
        st.markdown("### Top Hiring Companies")
        if stats["by_company"]:
            c_df = pd.DataFrame(stats["by_company"]).set_index("Company")
            st.bar_chart(c_df["Open Roles"], height=260, color="#34d399")
    with a4:
        st.markdown("### Jobs Updated Timeline (Newest Days)")
        if stats["by_date"]:
            t_df = pd.DataFrame(stats["by_date"]).set_index("Date")
            st.bar_chart(t_df["Jobs Updated"], height=260, color="#fb923c")

    st.divider()
    group_choice = st.radio(
        "Group jobs by",
        ["Domain (AIML, ML, DL, CV, NLP)", "Level (Junior, Mid-Level, Master's)"],
        horizontal=True,
    )
    group_by = "domain" if group_choice.startswith("Domain") else "level"
    user_skills: set[str] = st.session_state.get("cv_skills", set())

    # Overall top skills chart
    st.markdown("### Top Skills Across All Jobs")
    overall = analyzer.overall_top_skills(jobs, limit=15)
    if overall:
        ov_df = pd.DataFrame(overall).set_index("skill")
        st.bar_chart(ov_df["pct"], height=260, color="#38bdf8")

    st.divider()
    grouped = analyzer.analyze_jobs_by_category(jobs, group_by=group_by)

    for cat_name, info in grouped.items():
        with st.expander(f"**{cat_name}** — {info['count']} jobs", expanded=True):
            top_comps = ", ".join(f"{c} ({n})" for c, n in info["top_companies"])
            st.markdown(f"**Top Hiring Companies:** {top_comps}")

            skills = info["top_skills"]
            if not skills:
                st.caption("No specific technical skills detected in this category yet.")
                continue

            if user_skills:
                have = [s for s in skills if s["skill"] in user_skills]
                missing = [s for s in skills if s["skill"] not in user_skills]
                c_left, c_right = st.columns(2)
                with c_left:
                    st.markdown("**✅ Skills you already have**")
                    if have:
                        badges = "".join(
                            f'<span class="badge b-skill">{html.escape(s["skill"])} ({s["pct"]}%)</span>'
                            for s in have
                        )
                        st.markdown(badges, unsafe_allow_html=True)
                    else:
                        st.caption("None of the top skills matched your CV yet.")
                with c_right:
                    st.markdown("**🎯 Top skills to learn next**")
                    if missing:
                        badges = "".join(
                            f'<span class="badge b-level">{html.escape(s["skill"])} ({s["pct"]}%)</span>'
                            for s in missing
                        )
                        st.markdown(badges, unsafe_allow_html=True)
                    else:
                        st.caption("You cover all top skills in this category!")
            else:
                badges = "".join(
                    f'<span class="badge b-domain">{html.escape(s["skill"])} ({s["pct"]}%)</span>'
                    for s in skills
                )
                st.markdown(f"**Most Common Skills to Learn:**<br>{badges}", unsafe_allow_html=True)

            sk_df = pd.DataFrame(skills[:12]).set_index("skill")
            st.bar_chart(sk_df["pct"], height=200, color="#818cf8")


def render_scholarships_tab() -> None:
    st.subheader("🎓 MSc & PhD Scholarships — Computational Math · AI / ML · Computer Vision")
    st.caption(
        "Curated **Fully Funded** and **Partially Funded** programs from verified universities, "
        "governments, and research labs worldwide."
    )

    if SCHOLARSHIPS_PATH.exists():
        try:
            payload = json.loads(SCHOLARSHIPS_PATH.read_text(encoding="utf-8"))
            items = payload.get("scholarships", scholarships.CURATED_SCHOLARSHIPS)
            portals = payload.get("portals", scholarships.DIRECT_SCHOLARSHIP_PORTALS)
        except (json.JSONDecodeError, OSError):
            items = scholarships.CURATED_SCHOLARSHIPS
            portals = scholarships.DIRECT_SCHOLARSHIP_PORTALS
    else:
        items = scholarships.CURATED_SCHOLARSHIPS
        portals = scholarships.DIRECT_SCHOLARSHIP_PORTALS

    with st.expander("Live Funded PhD & MSc Portals (EURAXESS, FindAPhD, AcademicPositions, DAAD)"):
        pcols = st.columns(2)
        for idx, p in enumerate(portals):
            with pcols[idx % 2]:
                st.link_button(p["name"], p["url"], help=p["note"], use_container_width=True)

    f1, f2, f3, f4 = st.columns(4)
    with f1:
        fund_sel = st.multiselect("Funding", ["Fully Funded", "Partially Funded"], default=[])
    with f2:
        deg_sel = st.multiselect("Degree", ["MSc", "PhD"], default=[])
    with f3:
        field_sel = st.multiselect(
            "Field",
            ["Computational Math", "AI / ML", "Computer Vision", "DL / NLP"],
            default=[],
        )
    with f4:
        q_sch = st.text_input("Search scholarship / country", placeholder="e.g. Germany, KAUST, ETH...")

    filtered = items
    if fund_sel:
        filtered = [s for s in filtered if s.get("funding") in fund_sel]
    if deg_sel:
        filtered = [s for s in filtered if any(d in s.get("degree", "") for d in deg_sel)]
    if field_sel:
        filtered = [s for s in filtered if any(f in s.get("fields", "") for f in field_sel)]
    if q_sch:
        ql = q_sch.lower()
        filtered = [
            s for s in filtered
            if ql in s.get("name", "").lower()
            or ql in s.get("provider", "").lower()
            or ql in s.get("country", "").lower()
            or ql in s.get("fields", "").lower()
        ]

    fully_count = sum(1 for s in filtered if s.get("funding") == "Fully Funded")
    part_count = sum(1 for s in filtered if s.get("funding") == "Partially Funded")
    st.markdown(
        f"""
        <div class="kpi-row">
          <div class="kpi-card"><div class="kpi-label">Scholarships Shown</div><div class="kpi-value">{len(filtered)}</div></div>
          <div class="kpi-card"><div class="kpi-label">Fully Funded</div><div class="kpi-value">{fully_count}</div></div>
          <div class="kpi-card"><div class="kpi-label">Partially Funded</div><div class="kpi-value">{part_count}</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not filtered:
        st.info("No scholarships match those filters.")
        return

    for s in filtered:
        is_full = s.get("funding") == "Fully Funded"
        f_cls = "score-hi" if is_full else "score-mid"
        deg_badges = _badges(s.get("degree", ""), "b-degree")
        fld_badges = _badges(s.get("fields", ""), "b-domain")
        st.markdown(
            f"""
            <div class="job-card">
              <div class="job-header">
                <div>
                  <div class="job-company">{html.escape(s["provider"])} · {html.escape(s["country"])}</div>
                  <div class="job-title">{html.escape(s["name"])}</div>
                  <div class="job-meta">💰 {html.escape(s["coverage"])}</div>
                  <div class="job-meta">🗓 Typical deadline: {html.escape(s["deadline"])}</div>
                </div>
                <div class="score-pill {f_cls}">{html.escape(s["funding"])}</div>
              </div>
              <div>{deg_badges}{fld_badges}</div>
              <a class="apply-btn" href="{html.escape(s["url"])}" target="_blank" rel="noopener">Official Page &amp; Apply ↗</a>
            </div>
            """,
            unsafe_allow_html=True,
        )

    csv_bytes = pd.DataFrame(filtered).to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "Download scholarships (CSV)",
        data=csv_bytes,
        file_name="msc_phd_scholarships.csv",
        mime="text/csv",
    )


def _classify_region(location: str) -> str:
    loc_l = location.lower()
    if any(k in loc_l for k in ("egypt", "cairo", "alexandria", "giza", "smart village", "new cairo")):
        return "Egypt"
    if any(k in loc_l for k in ("remote", "anywhere", "worldwide", "distributed")):
        return "Remote"
    return "Abroad"


def render_internships_tab(jobs: list[dict], filters: dict) -> None:
    st.subheader("🌍 Internships — Inside Egypt & Abroad (AI · Data Science · CV)")
    st.caption(
        "Combines **live crawled internships** from our 80+ trusted companies with "
        "**curated direct portals** inside Egypt and worldwide."
    )

    f1, f2 = st.columns([2, 2])
    with f1:
        region_sel = st.radio(
            "Location",
            ["All", "🇪🇬 Inside Egypt", "🌍 Abroad", "🌐 Remote"],
            horizontal=True,
        )
    with f2:
        field_sel = st.multiselect(
            "Track",
            ["AI / ML", "Data Science", "Computer Vision"],
            default=[],
        )

    def _matches_field(text: str) -> bool:
        if not field_sel:
            return True
        t = text.lower()
        for f in field_sel:
            if f == "AI / ML" and any(k in t for k in ("ai", "ml", "machine learning", "deep learning", "dl", "nlp", "llm")):
                return True
            if f == "Data Science" and any(k in t for k in ("data scien", "analytics", "data / science", "forecast")):
                return True
            if f == "Computer Vision" and any(k in t for k in ("cv", "computer vision", "vision", "perception", "image")):
                return True
        return False

    region_map = {
        "🇪🇬 Inside Egypt": "Egypt",
        "🌍 Abroad": "Abroad",
        "🌐 Remote": "Remote",
    }
    target_region = region_map.get(region_sel)

    # 1) Curated trusted programs (Egypt + Abroad) — reload config if Streamlit cached an older version
    egypt_programs = getattr(config, "EGYPT_INTERNSHIP_PROGRAMS", None)
    abroad_programs = getattr(config, "ABROAD_INTERNSHIP_PROGRAMS", None)
    if egypt_programs is None or abroad_programs is None:
        import importlib
        importlib.reload(config)
        egypt_programs = getattr(config, "EGYPT_INTERNSHIP_PROGRAMS", [])
        abroad_programs = getattr(config, "ABROAD_INTERNSHIP_PROGRAMS", [])
    all_curated = egypt_programs + abroad_programs
    curated_filtered = [
        p for p in all_curated
        if (target_region is None or p["region"] == target_region)
        and _matches_field(p["fields"] + " " + p["note"])
    ]

    # 2) Live crawled internships from jobs.json
    live_interns = []
    for j in jobs:
        title_l = str(j.get("title", "")).lower()
        role_l = str(j.get("role_tags", "")).lower()
        is_intern = "intern" in role_l or "intern" in title_l or "co-op" in title_l or "trainee" in title_l
        if not is_intern:
            continue
        reg = _classify_region(str(j.get("location", "")))
        if target_region and reg != target_region:
            continue
        if not _matches_field(f"{j.get('title','')} {j.get('domains','')} {j.get('role_tags','')}"):
            continue
        jc = dict(j)
        jc["_region"] = reg
        live_interns.append(jc)

    live_interns = sort_jobs(live_interns, filters.get("sort_by", "Newest → Oldest"))

    st.markdown(
        f"""
        <div class="kpi-row">
          <div class="kpi-card"><div class="kpi-label">Live Crawled Interns</div><div class="kpi-value">{len(live_interns)}</div></div>
          <div class="kpi-card"><div class="kpi-label">Curated Programs</div><div class="kpi-value">{len(curated_filtered)}</div></div>
          <div class="kpi-card"><div class="kpi-label">Egypt Portals</div><div class="kpi-value">{sum(1 for p in curated_filtered if p['region']=='Egypt')}</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### 🏢 Trusted Companies & Portals (Direct Links)")
    if curated_filtered:
        for p in curated_filtered:
            r_badge = (
                '<span class="badge b-new24">🇪🇬 EGYPT</span>'
                if p["region"] == "Egypt"
                else ('<span class="badge b-skill">🌐 REMOTE</span>' if p["region"] == "Remote" else '<span class="badge b-role">🌍 ABROAD</span>')
            )
            f_badges = _badges(p["fields"], "b-domain")
            st.markdown(
                f"""
                <div class="job-card">
                  <div class="job-header">
                    <div>
                      <div class="job-company">{html.escape(p["location"])} &nbsp;{r_badge}</div>
                      <div class="job-title">{html.escape(p["company"])}</div>
                      <div class="job-meta">{html.escape(p["note"])}</div>
                    </div>
                  </div>
                  <div>{f_badges}</div>
                  <a class="apply-btn" href="{html.escape(p["url"])}" target="_blank" rel="noopener">View Internships ↗</a>
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.info("No curated portals match this filter.")

    st.divider()
    st.markdown("### ⚡ Live Crawled Internship Openings")
    if live_interns:
        for job in live_interns[:40]:
            render_job_card(job, show_score=False)
    else:
        st.info(
            "No live crawled internships matched the selected region/track right now. "
            "Check the **Trusted Companies & Portals** above (especially Valeo, Microsoft Egypt, WUZZUF & LinkedIn for Egypt!)."
        )


def main() -> None:
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
    jobs, generated_at = load_jobs_data()

    st.markdown(
        f"""
        <div class="hero">
          <h1>AI / ML Job Radar</h1>
          <p>
            FAANG · MAANG · FAANG+ &amp; top AI labs — curated for
            <strong>AI/ML · ML · DL · CV · NLP</strong> (Junior, Mid-Level &amp; Master's).
            &nbsp;·&nbsp; Last updated: <strong>{html.escape(format_timestamp(generated_at))}</strong>
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.sidebar:
        st.header("Filters & Sort")
        sort_by = st.selectbox(
            "Sort jobs by",
            ["Newest → Oldest", "Oldest → Newest", "Company (A–Z)", "Title (A–Z)"],
            index=0,
        )
        only_24h = st.toggle("⚡ Last 24 Hours only", value=False)
        only_bs_ms = st.toggle("🎓 Bachelor's & Master's only", value=False)
        role_tags = st.multiselect(
            "Role Tags",
            list(config.ROLE_TAG_KEYWORDS.keys()),
            default=[],
            help="Filter by Research, Engineering, Data / Science, Intern, New Grad",
        )
        degrees = st.multiselect("Degree", ["Bachelor's", "Master's"], default=[])
        search_q = st.text_input("Search", placeholder="PyTorch, LLM, vision, intern...")
        selected_domains = st.multiselect("Domain", sorted(config.DOMAIN_KEYWORDS.keys()), default=[])
        selected_levels = st.multiselect(
            "Level", ["Junior", "Mid-Level", "Master's", "Unspecified (Non-Senior)"], default=[]
        )
        companies = sorted({j.get("company", "") for j in jobs if j.get("company")})
        selected_companies = st.multiselect("Company", companies, default=[])
        location_q = st.text_input("Location contains", placeholder="Remote, London, New York...")

        st.divider()
        st.caption("Auto-updates every **6 hours** via GitHub Actions.")
        if st.button("Run Live Crawl Now", use_container_width=True):
            with st.spinner("Crawling Greenhouse, Ashby, Lever, and Amazon Jobs..."):
                crawler.main()
            st.success("Updated!")
            st.rerun()

    filters = {
        "sort_by": sort_by,
        "only_24h": only_24h,
        "only_bs_ms": only_bs_ms,
        "role_tags": role_tags,
        "degrees": degrees,
        "search_q": search_q,
        "domains": selected_domains,
        "levels": selected_levels,
        "companies": selected_companies,
        "location_q": location_q,
    }

    with st.expander("Direct FAANG / MAANG Career Links (Google, Meta, Apple, Microsoft, Netflix, NVIDIA)"):
        cols = st.columns(4)
        for idx, link in enumerate(config.DIRECT_FAANG_SEARCH_LINKS):
            with cols[idx % 4]:
                st.link_button(link["company"], link["url"], help=link["note"], use_container_width=True)

    if not jobs:
        st.info("No job data yet (`output/jobs.json`). Click **Run Live Crawl Now** in the sidebar.")
        return

    tab_24h, tab_intern, tab_all, tab_roadmap, tab_cv, tab_sch = st.tabs([
        "⚡ Last 24h (BS/MS)",
        "🌍 Internships (Egypt & Abroad)",
        "🔥 Browse Jobs",
        "📊 Skill Roadmap",
        "🎯 Match with My CV",
        "🎓 Scholarships (MSc/PhD)",
    ])
    with tab_24h:
        render_last_24h_tab(jobs, filters)
    with tab_intern:
        render_internships_tab(jobs, filters)
    with tab_all:
        render_browse_tab(jobs, filters)
    with tab_roadmap:
        render_roadmap_tab(jobs)
    with tab_cv:
        render_cv_tab(jobs, filters)
    with tab_sch:
        render_scholarships_tab()


if __name__ == "__main__":
    main()
