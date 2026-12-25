"""Streamlit Dashboard for the AI/ML/DL/CV/NLP Job Crawler + CV Matcher."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import streamlit as st

import config
import crawler
import matcher

DATA_PATH = Path(__file__).parent / "output" / "jobs.json"

st.set_page_config(
    page_title="AI / ML / DL / CV / NLP Jobs",
    page_icon="🤖",
    layout="wide",
)


def load_jobs_data() -> tuple[list[dict], str]:
    if not DATA_PATH.exists():
        return [], ""
    try:
        payload = json.loads(DATA_PATH.read_text(encoding="utf-8"))
        return payload.get("jobs", []), payload.get("generated_at", "")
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


def render_browse_tab(jobs: list[dict], filters: dict) -> None:
    df = pd.DataFrame(jobs)

    if filters["search_q"]:
        q = filters["search_q"].lower()
        df = df[
            df["title"].str.lower().str.contains(q, na=False)
            | df["company"].str.lower().str.contains(q, na=False)
            | df["domains"].str.lower().str.contains(q, na=False)
        ]

    if filters["domains"]:
        df = df[df["domains"].apply(lambda d: any(dom in str(d).split(", ") for dom in filters["domains"]))]

    if filters["levels"]:
        df = df[df["levels"].apply(lambda l: any(lv in str(l).split(", ") for lv in filters["levels"]))]

    if filters["companies"]:
        df = df[df["company"].isin(filters["companies"])]

    if filters["location_q"]:
        df = df[df["location"].str.lower().str.contains(filters["location_q"].lower(), na=False)]

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Matching Jobs", len(df))
    m2.metric("Companies", df["company"].nunique() if not df.empty else 0)
    m3.metric("Junior / New Grad", int(df["levels"].str.contains("Junior", na=False).sum()) if not df.empty else 0)
    m4.metric("Master's / Intern", int(df["levels"].str.contains("Master", na=False).sum()) if not df.empty else 0)

    display_cols = ["company", "title", "domains", "levels", "location", "updated_at", "url"]
    st.dataframe(
        df[display_cols].sort_values(by=["updated_at", "company"], ascending=[False, True]),
        use_container_width=True,
        hide_index=True,
        column_config={
            "company": st.column_config.TextColumn("Company", width="small"),
            "title": st.column_config.TextColumn("Title", width="large"),
            "domains": st.column_config.TextColumn("Domains", width="small"),
            "levels": st.column_config.TextColumn("Levels", width="medium"),
            "location": st.column_config.TextColumn("Location", width="medium"),
            "updated_at": st.column_config.TextColumn("Updated", width="small"),
            "url": st.column_config.LinkColumn("Apply", display_text="Open Job"),
        },
    )

    csv_bytes = df[display_cols].to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label="Download filtered jobs (CSV)",
        data=csv_bytes,
        file_name="ai_ml_jobs_filtered.csv",
        mime="text/csv",
    )


def render_cv_tab(jobs: list[dict], filters: dict) -> None:
    st.subheader("Upload your CV to get personalized job recommendations")
    st.caption(
        "Your CV is processed **locally in memory** — nothing is saved or sent to any external API."
    )

    c1, c2 = st.columns([1, 1])
    with c1:
        uploaded = st.file_uploader(
            "Upload CV (PDF, DOCX, or TXT)",
            type=["pdf", "docx", "txt", "md"],
        )
    with c2:
        pasted = st.text_area(
            "Or paste your CV / skills text here",
            height=130,
            placeholder="e.g. M.Sc. in Computer Science, PyTorch, Computer Vision, YOLO, LLMs, RAG, Python, Docker...",
        )

    cv_text = ""
    if uploaded is not None:
        try:
            cv_text = matcher.extract_text_from_upload(uploaded.name, uploaded.getvalue())
        except RuntimeError as exc:
            st.error(str(exc))
            return
        except Exception as exc:  # noqa: BLE001
            st.error(f"Could not read file: {exc}")
            return
    elif pasted.strip():
        cv_text = pasted.strip()

    if not cv_text.strip():
        st.info("Upload a PDF/DOCX/TXT resume or paste your skills to see your top matching roles.")
        return

    profile = matcher.parse_cv(cv_text)

    # Profile summary
    st.markdown("### Detected CV Profile")
    p1, p2, p3 = st.columns(3)
    p1.metric("Skills Found", len(profile.skills))
    p2.metric("Detected Domains", ", ".join(profile.domains) if profile.domains else "General AI/ML")
    p3.metric("Estimated Level", ", ".join(profile.levels))

    if profile.skills:
        st.write("**Extracted skills:** " + " · ".join(f"`{s}`" for s in profile.skills[:25]))

    min_score = st.slider("Minimum Match %", min_value=0, max_value=90, value=25, step=5)
    recs = matcher.recommend_jobs(profile, jobs, min_score=min_score)

    # Optional sidebar filters also apply to CV recommendations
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
        st.warning("No jobs matched above that threshold. Try lowering **Minimum Match %** or widening sidebar filters.")
        return

    rec_df = pd.DataFrame(recs)
    show_cols = [
        "match_score", "company", "title", "matched_domains",
        "matched_skills", "levels", "location", "url",
    ]

    st.success(f"Found **{len(rec_df)}** recommended jobs for your CV!")
    st.dataframe(
        rec_df[show_cols],
        use_container_width=True,
        hide_index=True,
        column_config={
            "match_score": st.column_config.ProgressColumn(
                "Match %", format="%d%%", min_value=0, max_value=100, width="small"
            ),
            "company": st.column_config.TextColumn("Company", width="small"),
            "title": st.column_config.TextColumn("Title", width="large"),
            "matched_domains": st.column_config.TextColumn("Matched Domains", width="small"),
            "matched_skills": st.column_config.TextColumn("Matched Skills", width="medium"),
            "levels": st.column_config.TextColumn("Levels", width="small"),
            "location": st.column_config.TextColumn("Location", width="medium"),
            "url": st.column_config.LinkColumn("Apply", display_text="Open Job"),
        },
    )

    csv_bytes = rec_df[show_cols].to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label="Download recommended jobs (CSV)",
        data=csv_bytes,
        file_name="ai_ml_recommended_jobs.csv",
        mime="text/csv",
    )


def main() -> None:
    st.title("AI / ML / DL / CV / NLP Jobs")
    st.caption(
        "FAANG / MAANG / FAANG+ & top AI companies — filtered for "
        "**Junior, Mid-Level, and Master's** roles. Auto-updated every **6 hours** via GitHub Actions."
    )

    jobs, generated_at = load_jobs_data()

    with st.sidebar:
        st.header("Filters")
        search_q = st.text_input("Search title / keyword", placeholder="e.g. PyTorch, LLM, vision, intern...")

        all_domains = sorted(config.DOMAIN_KEYWORDS.keys())
        selected_domains = st.multiselect("Domain", all_domains, default=[])

        level_options = ["Junior", "Mid-Level", "Master's", "Unspecified (Non-Senior)"]
        selected_levels = st.multiselect("Level", level_options, default=[])

        companies = sorted({j.get("company", "") for j in jobs if j.get("company")})
        selected_companies = st.multiselect("Company", companies, default=[])

        location_q = st.text_input("Location contains", placeholder="e.g. Remote, London, New York")

        st.divider()
        st.write(f"**Last updated:** {format_timestamp(generated_at)}")
        if st.button("Run Live Crawl Now", use_container_width=True):
            with st.spinner("Crawling Greenhouse, Ashby, Lever, and Amazon Jobs..."):
                crawler.main()
            st.success("Jobs updated! Reloading...")
            st.rerun()

    filters = {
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
                st.link_button(
                    f"{link['company']}",
                    link["url"],
                    help=link["note"],
                    use_container_width=True,
                )

    if not jobs:
        st.info(
            "No crawled job data found yet (`output/jobs.json`). "
            "Click **Run Live Crawl Now** in the sidebar or wait for the GitHub Actions schedule."
        )
        return

    tab_all, tab_cv = st.tabs(["📋 Browse All Jobs", "🎯 Match with My CV"])
    with tab_all:
        render_browse_tab(jobs, filters)
    with tab_cv:
        render_cv_tab(jobs, filters)


if __name__ == "__main__":
    main()
