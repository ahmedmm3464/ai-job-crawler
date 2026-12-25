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

# Curated high-trust internships (Inside Egypt & Abroad) for AI, Data Science & CV
EGYPT_INTERNSHIP_PROGRAMS = [
    {
        "company": "Valeo Egypt (Smart Village)",
        "fields": "Computer Vision, AI / ML, Deep Learning",
        "location": "Smart Village, Giza / Cairo, Egypt",
        "region": "Egypt",
        "note": "One of the strongest hubs in Egypt for CV, autonomous driving & embedded AI internships.",
        "url": "https://valeo.wd3.myworkdayjobs.com/valeo_jobs?q=Egypt%20intern",
    },
    {
        "company": "Microsoft Egypt (ATDC / Cairo)",
        "fields": "AI / ML, Data Science, NLP",
        "location": "Cairo, Egypt",
        "region": "Egypt",
        "note": "Software, Data & Applied AI Engineering internships and Explorer programs.",
        "url": "https://jobs.careers.microsoft.com/global/en/search?q=intern&lc=Egypt",
    },
    {
        "company": "Siemens Digital Industries Software (Cairo)",
        "fields": "AI / ML, Data Science, Computer Vision",
        "location": "Cairo, Egypt",
        "region": "Egypt",
        "note": "EDA, simulation, ML & computer vision engineering internships.",
        "url": "https://jobs.siemens.com/careers?query=intern&location=Egypt",
    },
    {
        "company": "Orange Innovation Egypt",
        "fields": "AI / ML, Data Science, NLP",
        "location": "Smart Village, Cairo, Egypt",
        "region": "Egypt",
        "note": "AI labs & Data Science graduate/summer internships in Cairo.",
        "url": "https://orange.jobs/jobs/search.do?keyword=Egypt+intern",
    },
    {
        "company": "_VOIS (Vodafone Intelligent Solutions Egypt)",
        "fields": "Data Science, AI / ML",
        "location": "Smart Village / Alexandria, Egypt",
        "region": "Egypt",
        "note": "Data Science, Analytics & AI Engineering programs (Discover / Interns).",
        "url": "https://jobs.vodafone.com/careers?query=intern&location=Egypt",
    },
    {
        "company": "IBM Egypt",
        "fields": "AI / ML, Data Science",
        "location": "Giza / Cairo, Egypt",
        "region": "Egypt",
        "note": "AI, Data & Cloud engineering internships.",
        "url": "https://www.ibm.com/careers/search?field_keyword_05[0]=Egypt&q=intern",
    },
    {
        "company": "Dell Technologies Egypt",
        "fields": "AI / ML, Data Science",
        "location": "Cairo, Egypt",
        "region": "Egypt",
        "note": "AI/ML, Big Data & Software engineering internships.",
        "url": "https://jobs.dell.com/search-jobs/intern/Egypt/",
    },
    {
        "company": "WUZZUF — Egypt AI / DS / CV Interns",
        "fields": "AI / ML, Data Science, Computer Vision",
        "location": "Cairo / Alexandria / Remote (Egypt)",
        "region": "Egypt",
        "note": "Live local search for AI, Data Science & Computer Vision internships in Egypt.",
        "url": "https://wuzzuf.net/search/jobs/?q=machine%20learning%20intern%20OR%20data%20science%20intern%20OR%20computer%20vision%20intern",
    },
    {
        "company": "LinkedIn — Egypt AI / DS / CV Interns",
        "fields": "AI / ML, Data Science, Computer Vision",
        "location": "Egypt",
        "region": "Egypt",
        "note": "Live LinkedIn search filtered to internships in Egypt.",
        "url": "https://www.linkedin.com/jobs/search/?keywords=AI%20OR%20%22Data%20Science%22%20OR%20%22Computer%20Vision%22%20intern&location=Egypt",
    },
]

ABROAD_INTERNSHIP_PROGRAMS = [
    {
        "company": "NVIDIA Internships (DL / CV / Robotics)",
        "fields": "Computer Vision, Deep Learning, AI / ML",
        "location": "US / Europe / Global",
        "region": "Abroad",
        "note": "World-leading Computer Vision, CUDA, Robotics & Deep Learning internships.",
        "url": "https://nvidia.wd5.myworkdayjobs.com/NVIDIAExternalCareerSite?q=intern",
    },
    {
        "company": "Google Research & AI Internships",
        "fields": "AI / ML, Computer Vision, Data Science, NLP",
        "location": "US / Europe / UK / Global",
        "region": "Abroad",
        "note": "MS/BS/PhD Research & Software Engineering AI internships.",
        "url": "https://www.google.com/about/careers/applications/jobs/results/?q=machine%20learning%20intern&target_level=INTERN_AND_APPRENTICE",
    },
    {
        "company": "Meta AI / FAIR Internships",
        "fields": "Computer Vision, AI / ML, NLP",
        "location": "US / London / Paris / Zurich",
        "region": "Abroad",
        "note": "Research Scientist & ML Engineer internships.",
        "url": "https://www.metacareers.com/jobs?q=intern%20machine%20learning",
    },
    {
        "company": "Amazon Applied Scientist / ML Interns",
        "fields": "AI / ML, Computer Vision, Data Science, NLP",
        "location": "US / Europe / UK / Canada",
        "region": "Abroad",
        "note": "Huge number of MS/PhD Applied Scientist & Data Science internships.",
        "url": "https://www.amazon.jobs/en/search?base_query=applied+scientist+intern&sort=recent",
    },
    {
        "company": "Apple AI / ML & CV Internships",
        "fields": "Computer Vision, AI / ML, Deep Learning",
        "location": "US / UK / Europe",
        "region": "Abroad",
        "note": "Computer Vision, On-device ML & Siri/NLP internships.",
        "url": "https://jobs.apple.com/en-us/search?search=machine%20learning%20intern",
    },
    {
        "company": "CERN openlab Summer Student (DS / ML / Math)",
        "fields": "Data Science, AI / ML, Computational Math",
        "location": "Geneva, Switzerland (Fully Funded)",
        "region": "Abroad",
        "note": "Paid summer program for Bachelor's & Master's students worldwide (including Egypt!).",
        "url": "https://openlab.cern/education",
    },
    {
        "company": "Tesla AI / Autopilot Internships",
        "fields": "Computer Vision, Deep Learning, AI / ML",
        "location": "US / Europe",
        "region": "Abroad",
        "note": "Perception, 3D Vision, Planning & Neural Network internships.",
        "url": "https://www.tesla.com/careers/search/?query=intern%20computer%20vision",
    },
    {
        "company": "Hugging Face Internships",
        "fields": "NLP, Computer Vision, AI / ML",
        "location": "Remote / France / US",
        "region": "Remote",
        "note": "Open-source ML, multimodal CV/NLP & research internships.",
        "url": "https://apply.workable.com/huggingface/",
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
