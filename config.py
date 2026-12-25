"""Configuration for the AI/ML Job Crawler."""

# Domain keywords mapped to clean tags
DOMAIN_KEYWORDS = {
    "AIML": [
        "ai/ml", "ai / ml", "artificial intelligence", "applied ai",
        "applied scientist", "research scientist", "generative ai", "genai",
        "ai engineer", "ai researcher", "foundation model", "multimodal",
    ],
    "ML": [
        "machine learning", "ml engineer", "mle", "mlops",
        "recommendation system", "ranking engineer", "forecasting",
        "data scientist", "predictive model",
    ],
    "DL": [
        "deep learning", "neural network", "pytorch", "tensorflow",
        "reinforcement learning", "rlhf", "transformer", "diffusion",
        "gpu", "cuda", "model training", "model optimization",
    ],
    "CV": [
        "computer vision", "vision engineer", "image processing",
        "object detection", "segmentation", "slam", "3d vision",
        "perception", "video understanding", "visual ai", "ocr",
        "autonomous", "robotics perception",
    ],
    "NLP": [
        "nlp", "natural language", "llm", "large language model",
        "speech recognition", "asr", "tts", "text-to-speech",
        "information retrieval", "rag", "search relevance",
        "computational linguistics", "conversational ai", "nlu", "nlg",
    ],
}

# Level detection keywords (title-first, then description snippet)
LEVEL_KEYWORDS = {
    "Junior": [
        "junior", "jr.", "jr ", "entry level", "entry-level",
        "new grad", "university grad", "early career", "associate",
        "level 1", "l3", "ic1", "ic2", "e3", "sde i", "sde 1",
        "ml engineer i", "scientist i", "graduate",
    ],
    "Mid-Level": [
        "mid level", "mid-level", "intermediate", "ii", "l4", "ic3",
        "e4", "sde ii", "sde 2", "ml engineer ii", "scientist ii",
        "2+ years", "3+ years", "2-4 years", "3-5 years",
    ],
    "Master's": [
        "master's", "masters", "m.s.", "ms ", "msc", "m.sc",
        "graduate student", "master degree", "ms degree",
        "bs/ms", "b.s./m.s.", "ms/phd", "m.s./ph.d.",
        "research intern", "applied scientist intern", "ml intern",
    ],
}

# Titles containing these are excluded so results stay focused on Junior / Mid / Master's
EXCLUDE_TITLE_KEYWORDS = [
    "senior", "sr.", "sr ", "staff", "principal", "distinguished",
    "fellow", "director", "vp ", "vice president", "head of",
    "chief ", "engineering manager", "manager,", "lead ", "architect",
    "l5", "l6", "l7", "e5", "e6", "e7", "ic5", "ic6", "sde iii", "sde 3",
]

# Role track tags (Research vs Engineering vs Data vs Intern vs New Grad)
ROLE_TAG_KEYWORDS = {
    "Research": [
        "research", "scientist", "researcher", "applied scientist",
        "research scientist", "fellowship", "r&d", "ml scientist",
    ],
    "Engineering": [
        "engineer", "engineering", "developer", "sde", "swe",
        "mlops", "infrastructure", "platform", "systems", "backend",
    ],
    "Data / Science": [
        "data scientist", "data science", "analyst", "analytics",
        "forecasting", "statistician", "decision scientist",
    ],
    "Intern": [
        "intern", "internship", "co-op", "coop",
    ],
    "New Grad": [
        "new grad", "university grad", "early career", "entry level",
        "entry-level", "junior", "graduate program", "campus",
    ],
}

# Degree detection keywords (Bachelor's / Master's)
DEGREE_KEYWORDS = {
    "Bachelor's": [
        "bachelor", "bachelor's", "b.s.", "b.sc", "bsc", " bs ",
        "bs/ms", "b.s./m.s.", "undergrad", "undergraduate",
        "new grad", "university grad", "early career", "entry level",
        "entry-level", "sde i", "sde 1", "level 1",
    ],
    "Master's": [
        "master's", "masters", "m.s.", "m.sc", "msc", " ms ",
        "bs/ms", "b.s./m.s.", "ms/phd", "m.s./ph.d.",
        "graduate student", "master degree", "ms degree",
        "applied scientist intern", "research intern", "ml intern",
    ],
}

# Public Greenhouse boards (FAANG+ & trusted tech / AI companies)
GREENHOUSE_BOARDS = {
    # AI Labs & ML Infrastructure
    "Anthropic": "anthropic",
    "Databricks": "databricks",
    "Scale AI": "scaleai",
    "Cohere": "cohere",
    "Together AI": "togetherai",
    "Fireworks AI": "fireworksai",
    "Weights & Biases": "wandb",
    "Glean": "gleanwork",
    "Anyscale": "anyscale",
    "Labelbox": "labelbox",
    "Snorkel AI": "snorkelai",
    "Modular": "modular",
    "Stability AI": "stabilityai",
    "Character.AI": "character",
    "Pinecone": "pinecone",
    # Trusted Big Tech & Unicorns
    "Stripe": "stripe",
    "Airbnb": "airbnb",
    "Figma": "figma",
    "Discord": "discord",
    "DoorDash": "doordash",
    "Lyft": "lyft",
    "Reddit": "reddit",
    "Robinhood": "robinhood",
    "Coinbase": "coinbase",
    "Dropbox": "dropbox",
    "Pinterest": "pinterest",
    "Cloudflare": "cloudflare",
    "Duolingo": "duolingo",
    "Grammarly": "grammarly",
    "Datadog": "datadog",
    "Elastic": "elastic",
    "GitLab": "gitlab",
    "MongoDB": "mongodb",
    "Twilio": "twilio",
    "Okta": "okta",
    "Zscaler": "zscaler",
    "Samsara": "samsara",
    "Instacart": "instacart",
    "Block": "block",
    "Brex": "brex",
    "Chime": "chime",
    "Affirm": "affirm",
    "Asana": "asana",
    "Airtable": "airtable",
    "Canonical": "canonical",
    "Mozilla": "mozilla",
    "SpaceX": "spacex",
    "Anduril": "andurilindustries",
    "Nuro": "nuro",
    "Applied Intuition": "appliedintuition",
    "Shield AI": "shieldai",
    "Rivian": "rivian",
}

# Public Ashby boards (Top AI labs & high-trust tech startups)
ASHBY_BOARDS = {
    "OpenAI": "openai",
    "Perplexity": "perplexity",
    "Cursor": "anysphere",
    "Runway": "runway",
    "Harvey": "harvey",
    "Notion": "notion",
    "Linear": "linear",
    "Ramp": "ramp",
    "ElevenLabs": "elevenlabs",
    "LangChain": "langchain",
    "Replit": "replit",
    "Modal": "modal",
    "Vercel": "vercel",
    "Sierra": "sierra",
    "Writer": "writer",
    "Synthesia": "synthesia",
    "Baseten": "baseten",
    "Poolside": "poolside",
    "Mistral": "mistral",
    "Deepgram": "deepgram",
    "AssemblyAI": "assemblyai",
    "Cognition": "cognition",
}

# Public Lever boards (Trusted engineering & robotics companies)
LEVER_BOARDS = {
    "Palantir": "palantir",
    "Spotify": "spotify",
    "Zoox": "zoox",
    "Plaid": "plaid",
    "Wealthsimple": "wealthsimple",
    "Shield AI": "shieldai",
    "Nominal": "nominal",
}

# Direct search links for JS-heavy FAANG / MAANG portals (no public JSON API)
DIRECT_FAANG_SEARCH_LINKS = [
    {
        "company": "Google",
        "url": "https://www.google.com/about/careers/applications/jobs/results/?q=machine%20learning%20OR%20computer%20vision%20OR%20NLP&target_level=EARLY",
        "note": "Early career / Master's AI & ML",
    },
    {
        "company": "Meta",
        "url": "https://www.metacareers.com/jobs?q=machine%20learning",
        "note": "AI / ML / CV / NLP",
    },
    {
        "company": "Apple",
        "url": "https://jobs.apple.com/en-us/search?search=machine%20learning&sort=newest",
        "note": "ML / DL / CV / NLP",
    },
    {
        "company": "Microsoft",
        "url": "https://jobs.careers.microsoft.com/global/en/search?q=machine%20learning&l=en_us&pg=1&pgSz=20&o=Recent",
        "note": "AI / Applied Scientist / ML",
    },
    {
        "company": "Netflix",
        "url": "https://explore.jobs.netflix.net/careers?query=machine%20learning",
        "note": "ML / RecSys / Data Science",
    },
    {
        "company": "NVIDIA",
        "url": "https://nvidia.wd5.myworkdayjobs.com/NVIDIAExternalCareerSite?q=deep%20learning",
        "note": "DL / CV / AI / Robotics",
    },
    {
        "company": "Google DeepMind",
        "url": "https://deepmind.google/about/careers/",
        "note": "Research Scientist / Engineer",
    },
    {
        "company": "Amazon",
        "url": "https://www.amazon.jobs/en/search?base_query=machine+learning&sort=recent",
        "note": "Also crawled via JSON API",
    },
]

# Amazon public JSON search queries
AMAZON_QUERIES = [
    "machine learning",
    "deep learning",
    "computer vision",
    "nlp",
    "applied scientist",
]

REQUEST_TIMEOUT = 15
USER_AGENT = "Mozilla/5.0 (compatible; AI-ML-JobCrawler/1.0)"
