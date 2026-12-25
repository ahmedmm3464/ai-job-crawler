# AI / ML Job Crawler & Streamlit Dashboard

Collects **AI/ML, ML, DL, CV, and NLP** roles for **Junior, Mid-Level, and Master's** candidates across **FAANG / MAANG / FAANG+** and top AI companies.

## Features
- **Zero-dependency crawler** (`crawler.py`) using Python's standard library only.
- **Interactive Streamlit dashboard** (`app.py`) with filters by domain, level, company, location, and keyword + CSV download + live crawl button.
- **CV Job Matcher** (`matcher.py`) — upload your CV (`PDF`, `DOCX`, or `TXT`) or paste text to get personalized job recommendations ranked by match % (100% local, no API key required).
- **Automatic updates every 6 hours** via GitHub Actions (`.github/workflows/update_jobs.yml`).

## Sources Crawled
- **Greenhouse**: Databricks, Stripe, Airbnb, Scale AI, Anthropic, Cohere, Figma, Discord, DoorDash, Lyft, Reddit, Robinhood, Coinbase, Dropbox, Pinterest, Cloudflare, Duolingo, Grammarly
- **Ashby**: OpenAI, Perplexity, Cursor, Runway, Harvey, Notion, Linear, Ramp
- **Lever**: Palantir, Spotify
- **Amazon Jobs** public JSON API
- **Direct filtered links** inside the app for JS-heavy portals (Google, Meta, Apple, Microsoft, Netflix, NVIDIA, DeepMind).

## Run Locally
```bash
# 1) Crawl jobs once (no pip packages required)
python crawler.py

# 2) Run the Streamlit dashboard
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on GitHub + Streamlit Community Cloud
1. Create a new repository on [GitHub](https://github.com/new) (e.g. `ai-job-crawler`).
2. Push this project:
   ```bash
   git remote add origin https://github.com/<YOUR_USERNAME>/ai-job-crawler.git
   git branch -M main
   git push -u origin main
   ```
3. In GitHub repo → **Actions** tab → select **Update AI/ML Jobs** → **Run workflow** (to populate the first batch immediately).
   - After that, it runs automatically **every 6 hours** (`0 */6 * * *`). Edit `.github/workflows/update_jobs.yml` if you want every hour, every 12 hours, or daily.
4. Go to [share.streamlit.io](https://share.streamlit.io) → **New app** → pick your repo, branch `main`, main file `app.py` → **Deploy**.
