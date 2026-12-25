"""Streamlit Dashboard for the AI/ML/DL/CV/NLP Job Crawler."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import streamlit as st

import config
import crawler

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

    # Quick links for JS-heavy FAANG career portals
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

    df = pd.DataFrame(jobs)

    # Apply filters
    if search_q:
        q = search_q.lower()
        df = df[
            df["title"].str.lower().str.contains(q, na=False)
            | df["company"].str.lower().str.contains(q, na=False)
            | df["domains"].str.lower().str.contains(q, na=False)
        ]

    if selected_domains:
        df = df[df["domains"].apply(lambda d: any(dom in str(d).split(", ") for dom in selected_domains))]

    if selected_levels:
        df = df[df["levels"].apply(lambda l: any(lv in str(l).split(", ") for lv in selected_levels))]

    if selected_companies:
        df = df[df["company"].isin(selected_companies)]

    if location_q:
        df = df[df["location"].str.lower().str.contains(location_q.lower(), na=False)]

    # Metrics row
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Matching Jobs", len(df))
    m2.metric("Companies", df["company"].nunique() if not df.empty else 0)
    m3.metric("Junior / New Grad", int(df["levels"].str.contains("Junior", na=False).sum()) if not df.empty else 0)
    m4.metric("Master's / Intern", int(df["levels"].str.contains("Master", na=False).sum()) if not df.empty else 0)

    # Interactive table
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


if __name__ == "__main__":
    main()
