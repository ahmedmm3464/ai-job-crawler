"""Curated & live-updated Fully/Partially Funded MSc & PhD Scholarships tracker.

Covers:
  - Computational & Applied Mathematics
  - AI / ML / DL / NLP
  - Computer Vision (CV)

Saves output/scholarships.json for the Streamlit dashboard.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

OUTPUT_DIR = Path(__file__).parent / "output"

# Verified, high-trust recurring MSc & PhD scholarships and fellowships
CURATED_SCHOLARSHIPS: list[dict] = [
    # --- AI / ML / CV / Computational Math (Middle East & Global) ---
    {
        "name": "KAUST Fellowship (Applied Math & Computational Science / CS / AI)",
        "provider": "King Abdullah University of Science and Technology (KAUST)",
        "country": "Saudi Arabia",
        "degree": "MSc, PhD",
        "funding": "Fully Funded",
        "fields": "Computational Math, AI / ML, Computer Vision, DL / NLP",
        "coverage": "Full tuition + $20k–$30k annual stipend + housing + health insurance + relocation",
        "deadline": "Usually Oct – Jan (rolling)",
        "url": "https://admissions.kaust.edu.sa/fellowship.html",
    },
    {
        "name": "MBZUAI Graduate Scholarship (CV, ML, NLP, Robotics)",
        "provider": "Mohamed bin Zayed University of AI",
        "country": "UAE",
        "degree": "MSc, PhD",
        "funding": "Fully Funded",
        "fields": "AI / ML, Computer Vision, DL / NLP",
        "coverage": "100% tuition + monthly stipend + accommodation + health insurance",
        "deadline": "Usually Jan – Mar",
        "url": "https://mbzuai.ac.ae/study/admissions/",
    },
    # --- Europe ---
    {
        "name": "Erasmus Mundus Joint Masters (EMJM) — IPCV / AI / Math",
        "provider": "European Commission",
        "country": "Europe (Multi-country)",
        "degree": "MSc",
        "funding": "Fully Funded",
        "fields": "Computational Math, AI / ML, Computer Vision, DL / NLP",
        "coverage": "Full tuition + €1,400/month living allowance + travel/visa costs",
        "deadline": "Usually Oct – Feb (varies by program)",
        "url": "https://www.eacea.ec.europa.eu/scholarships/erasmus-mundus-catalogue_en",
    },
    {
        "name": "ELLIS PhD Program (AI, Machine Learning & Computer Vision)",
        "provider": "European Laboratory for Learning and Intelligent Systems",
        "country": "Europe (Multi-country)",
        "degree": "PhD",
        "funding": "Fully Funded",
        "fields": "AI / ML, Computer Vision, DL / NLP",
        "coverage": "Salaried PhD position (full living stipend + tuition + exchange funding)",
        "deadline": "Usually Oct – Nov",
        "url": "https://ellis.eu/phd-postdoc",
    },
    {
        "name": "Max Planck IMPRS PhD Fellowships (CS, AI, CV, Math)",
        "provider": "Max Planck Society",
        "country": "Germany",
        "degree": "PhD",
        "funding": "Fully Funded",
        "fields": "Computational Math, AI / ML, Computer Vision, DL / NLP",
        "coverage": "Full monthly salary/stipend + zero tuition + research travel grants",
        "deadline": "Usually Nov – Jan (varies by institute)",
        "url": "https://www.mpg.de/en/imprs",
    },
    {
        "name": "ETH Zurich Excellence Scholarship (ESOP)",
        "provider": "ETH Zurich",
        "country": "Switzerland",
        "degree": "MSc",
        "funding": "Fully Funded",
        "fields": "Computational Math, AI / ML, Computer Vision, DL / NLP",
        "coverage": "Full study & living costs (CHF 12,000/semester) + tuition waiver",
        "deadline": "Usually Nov – Dec",
        "url": "https://ethz.ch/students/en/studies/financial/scholarships/excellencescholarship.html",
    },
    {
        "name": "EPFL Excellence Fellowship",
        "provider": "EPFL",
        "country": "Switzerland",
        "degree": "MSc",
        "funding": "Partially Funded",
        "fields": "Computational Math, AI / ML, Computer Vision, DL / NLP",
        "coverage": "CHF 10,000/semester + reserved housing (tuition is low public fee)",
        "deadline": "Usually Dec / Mar",
        "url": "https://www.epfl.ch/education/master/master-excellence-fellowships/",
    },
    {
        "name": "DAAD Study Scholarships (STEM / AI / Computational Math)",
        "provider": "DAAD (German Academic Exchange Service)",
        "country": "Germany",
        "degree": "MSc, PhD",
        "funding": "Fully Funded",
        "fields": "Computational Math, AI / ML, Computer Vision, DL / NLP",
        "coverage": "€934–€1,300/month stipend + health insurance + travel allowance",
        "deadline": "Usually Aug – Nov",
        "url": "https://www2.daad.de/deutschland/stipendium/datenbank/en/21148-scholarship-database/",
    },
    {
        "name": "Marie Skłodowska-Curie Actions (MSCA) Doctoral Networks",
        "provider": "European Commission",
        "country": "Europe (Multi-country)",
        "degree": "PhD",
        "funding": "Fully Funded",
        "fields": "Computational Math, AI / ML, Computer Vision, DL / NLP",
        "coverage": "Competitive salaried PhD contract + mobility & family allowance",
        "deadline": "Rolling year-round on EURAXESS",
        "url": "https://euraxess.ec.europa.eu/jobs/search",
    },
    {
        "name": "Eiffel Excellence Scholarship",
        "provider": "Campus France",
        "country": "France",
        "degree": "MSc, PhD",
        "funding": "Partially Funded",
        "fields": "Computational Math, AI / ML, Computer Vision, DL / NLP",
        "coverage": "€1,181–€1,800/month allowance + travel + insurance (university tuition separate/waived)",
        "deadline": "Usually Oct – Jan (via university)",
        "url": "https://www.campusfrance.org/en/eiffel-scholarship-program-of-excellence",
    },
    # --- UK ---
    {
        "name": "Gates Cambridge Scholarship",
        "provider": "University of Cambridge",
        "country": "United Kingdom",
        "degree": "MSc, PhD",
        "funding": "Fully Funded",
        "fields": "Computational Math, AI / ML, Computer Vision, DL / NLP",
        "coverage": "Full University Composition Fee + £21,000+/year stipend + airfare + visa",
        "deadline": "Usually Oct – Dec",
        "url": "https://www.gatescambridge.org/",
    },
    {
        "name": "Clarendon Fund Scholarships",
        "provider": "University of Oxford",
        "country": "United Kingdom",
        "degree": "MSc, PhD",
        "funding": "Fully Funded",
        "fields": "Computational Math, AI / ML, Computer Vision, DL / NLP",
        "coverage": "Full course fees + generous living grant",
        "deadline": "Usually Dec – Jan (auto-considered on admission)",
        "url": "https://www.ox.ac.uk/clarendon",
    },
    {
        "name": "Chevening Scholarships (UK Master's)",
        "provider": "UK Government (FCDO)",
        "country": "United Kingdom",
        "degree": "MSc",
        "funding": "Fully Funded",
        "fields": "AI / ML, Computer Vision, Computational Math",
        "coverage": "Full tuition + monthly living stipend + flights + visa",
        "deadline": "Usually Aug – Nov",
        "url": "https://www.chevening.org/scholarships/",
    },
    {
        "name": "Commonwealth Scholarships (MSc & PhD)",
        "provider": "CSC UK",
        "country": "United Kingdom",
        "degree": "MSc, PhD",
        "funding": "Fully Funded",
        "fields": "Computational Math, AI / ML, Computer Vision, DL / NLP",
        "coverage": "Full tuition + airfare + living allowance",
        "deadline": "Usually Sep – Dec",
        "url": "https://cscuk.fcdo.gov.uk/scholarships/",
    },
    # --- North America & Industry Fellowships ---
    {
        "name": "Fulbright Foreign Student Program",
        "provider": "U.S. Department of State",
        "country": "United States",
        "degree": "MSc, PhD",
        "funding": "Fully Funded",
        "fields": "Computational Math, AI / ML, Computer Vision, DL / NLP",
        "coverage": "Tuition + airfare + living stipend + health insurance",
        "deadline": "Usually Feb – Jun (varies by country)",
        "url": "https://foreign.fulbrightonline.org/",
    },
    {
        "name": "Google PhD Fellowship (AI, ML, CV, NLP)",
        "provider": "Google Research",
        "country": "Global (US, Europe, Africa, Asia, etc.)",
        "degree": "PhD",
        "funding": "Fully Funded",
        "fields": "AI / ML, Computer Vision, DL / NLP",
        "coverage": "Full tuition + generous stipend + Google Research mentor (2–3 years)",
        "deadline": "Usually Mar – May (university nomination)",
        "url": "https://research.google/programs-and-events/phd-fellowship/",
    },
    {
        "name": "NVIDIA Graduate Fellowship Program",
        "provider": "NVIDIA",
        "country": "United States / Global",
        "degree": "PhD",
        "funding": "Partially Funded",
        "fields": "AI / ML, Computer Vision, DL / NLP, Computational Math",
        "coverage": "Up to $60,000 research award + summer internship opportunity",
        "deadline": "Usually Aug – Sep",
        "url": "https://research.nvidia.com/graduate-fellowships",
    },
    {
        "name": "Meta Research PhD Fellowship",
        "provider": "Meta AI",
        "country": "Global",
        "degree": "PhD",
        "funding": "Fully Funded",
        "fields": "AI / ML, Computer Vision, DL / NLP",
        "coverage": "2 years tuition & fees + $42,000/year stipend + conference travel",
        "deadline": "Usually Aug – Sep",
        "url": "https://research.facebook.com/fellowship/",
    },
    {
        "name": "Vector Institute AI Scholarship",
        "provider": "Vector Institute",
        "country": "Canada",
        "degree": "MSc",
        "funding": "Partially Funded",
        "fields": "AI / ML, Computer Vision, DL / NLP",
        "coverage": "CAD $17,500 scholarship for AI Master's students in Ontario",
        "deadline": "Usually Feb – Mar",
        "url": "https://vectorinstitute.ai/programs/scholarship/",
    },
    {
        "name": "Mila Graduate Scholarships (AI & Deep Learning)",
        "provider": "Mila – Quebec AI Institute",
        "country": "Canada",
        "degree": "MSc, PhD",
        "funding": "Partially Funded",
        "fields": "AI / ML, Computer Vision, DL / NLP",
        "coverage": "Competitive research funding / RAship + tuition support options",
        "deadline": "Usually Dec – Feb",
        "url": "https://mila.quebec/en/prospective-students",
    },
    # --- Asia & Africa ---
    {
        "name": "MEXT Scholarship (Research Students — MSc / PhD)",
        "provider": "Government of Japan",
        "country": "Japan",
        "degree": "MSc, PhD",
        "funding": "Fully Funded",
        "fields": "Computational Math, AI / ML, Computer Vision, DL / NLP",
        "coverage": "Full tuition + ¥143k–¥145k/month stipend + round-trip flights",
        "deadline": "Usually Apr – Jun (embassy track)",
        "url": "https://www.studyinjapan.go.jp/en/smap-stopj-applications-research.html",
    },
    {
        "name": "AIMS Master's in Mathematical Sciences & AI for Science",
        "provider": "African Institute for Mathematical Sciences (AIMS)",
        "country": "Africa (South Africa, Rwanda, Ghana, Senegal, Cameroon)",
        "degree": "MSc",
        "funding": "Fully Funded",
        "fields": "Computational Math, AI / ML, Computer Vision",
        "coverage": "Full tuition + accommodation + meals + travel + stipend",
        "deadline": "Usually Jan – Mar",
        "url": "https://nexteinstein.org/apply/",
    },
    {
        "name": "CSC Chinese Government Scholarship (STEM / AI / Math)",
        "provider": "China Scholarship Council",
        "country": "China",
        "degree": "MSc, PhD",
        "funding": "Fully Funded",
        "fields": "Computational Math, AI / ML, Computer Vision, DL / NLP",
        "coverage": "Full tuition + accommodation + monthly stipend + insurance",
        "deadline": "Usually Dec – Mar",
        "url": "https://www.campuschina.org/",
    },
]

# Direct live search portals for funded MSc/PhD openings
DIRECT_SCHOLARSHIP_PORTALS = [
    {
        "name": "EURAXESS (Funded EU PhDs — AI / Math)",
        "url": "https://euraxess.ec.europa.eu/jobs/search?keywords=machine+learning+OR+computational+mathematics+OR+computer+vision",
        "note": "Salaried PhD contracts across Europe",
    },
    {
        "name": "FindAPhD (AI / CV / Computational Math)",
        "url": "https://www.findaphd.com/phds/?Keywords=computational+mathematics+machine+learning+computer+vision&Funding=1",
        "note": "Filtered for funded PhD projects",
    },
    {
        "name": "AcademicPositions (PhD & MSc Funding)",
        "url": "https://academicpositions.com/find-jobs?keywords=computer+vision+machine+learning+computational+math",
        "note": "European & global university openings",
    },
    {
        "name": "DAAD Scholarship Database",
        "url": "https://www2.daad.de/deutschland/stipendium/datenbank/en/21148-scholarship-database/",
        "note": "Germany MSc & PhD scholarships",
    },
]


def save_scholarships() -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUTPUT_DIR / "scholarships.json"
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total": len(CURATED_SCHOLARSHIPS),
        "portals": DIRECT_SCHOLARSHIP_PORTALS,
        "scholarships": CURATED_SCHOLARSHIPS,
    }
    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {len(CURATED_SCHOLARSHIPS)} scholarships to {out_path}")
    return out_path


if __name__ == "__main__":
    save_scholarships()
