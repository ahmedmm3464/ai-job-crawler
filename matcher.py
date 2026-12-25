"""Lightweight CV parser and job recommendation engine (no external API required)."""

from __future__ import annotations

import io
import re
import zipfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass

import config

# Rich technical skill vocabulary for AI / ML / DL / CV / NLP roles
SKILL_KEYWORDS = [
    # Languages
    "python", "c++", "c#", "java", "go", "rust", "scala", "sql", "bash", "r ",
    # ML / DL frameworks
    "pytorch", "tensorflow", "keras", "jax", "flax", "scikit-learn", "sklearn",
    "xgboost", "lightgbm", "catboost", "onnx", "tensorrt", "triton", "cuda",
    # NLP / LLM
    "nlp", "natural language", "llm", "large language model", "transformers",
    "hugging face", "huggingface", "langchain", "llamaindex", "rag",
    "fine-tuning", "finetuning", "lora", "qlora", "peft", "rlhf", "dpo",
    "vllm", "bert", "gpt", "whisper", "asr", "tts", "nlu", "nlg",
    "information retrieval", "vector db", "pinecone", "faiss", "milvus", "chroma",
    # Computer Vision
    "computer vision", "opencv", "yolo", "detectron", "segmentation",
    "object detection", "ocr", "slam", "3d vision", "nerf", "gaussian splatting",
    "diffusion", "stable diffusion", "vit", "vision transformer", "cnn",
    "image processing", "video understanding", "perception", "point cloud",
    # Classic ML / Data / RecSys
    "machine learning", "deep learning", "reinforcement learning",
    "recommendation", "recsys", "ranking", "time series", "forecasting",
    "anomaly detection", "feature engineering", "a/b testing", "statistics",
    "bayesian", "optimization", "pandas", "numpy", "scipy",
    # MLOps / Infra / Cloud
    "mlops", "docker", "kubernetes", "kubeflow", "mlflow", "weights & biases",
    "wandb", "airflow", "prefect", "spark", "pyspark", "ray", "dask", "kafka",
    "fastapi", "flask", "grpc", "aws", "sagemaker", "gcp", "vertex ai", "azure",
    "ci/cd", "git", "linux",
]


@dataclass
class CVProfile:
    text: str
    skills: list[str]
    domains: list[str]
    levels: list[str]
    years_exp: int | None


def extract_text_from_upload(filename: str, data: bytes) -> str:
    """Extract plain text from PDF, DOCX, or TXT bytes."""
    name = filename.lower()
    if name.endswith(".pdf"):
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise RuntimeError("Missing 'pypdf' package. Run: pip install pypdf") from exc
        reader = PdfReader(io.BytesIO(data))
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    if name.endswith(".docx"):
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            xml_bytes = zf.read("word/document.xml")
        root = ET.fromstring(xml_bytes)
        texts = [elem.text for elem in root.iter() if elem.tag.endswith("}t") and elem.text]
        return " ".join(texts)

    # Default: plain text / markdown
    return data.decode("utf-8", errors="replace")


def _extract_skills(text_l: str) -> list[str]:
    found = []
    padded = f" {text_l} "
    for skill in SKILL_KEYWORDS:
        token = skill.strip()
        pattern = r"(?<![a-z0-9])" + re.escape(token) + r"(?![a-z0-9])"
        if re.search(pattern, padded):
            found.append(token)
    return sorted(set(found))


def _estimate_years(text_l: str) -> int | None:
    matches = re.findall(r"(\d+)\s*\+?\s*(?:years?|yrs?)\s*(?:of\s*)?(?:experience|exp)", text_l)
    if not matches:
        return None
    nums = [int(m) for m in matches if int(m) <= 25]
    return max(nums) if nums else None


def parse_cv(text: str) -> CVProfile:
    text_l = re.sub(r"\s+", " ", text.lower()).strip()
    skills = _extract_skills(text_l)

    domains = []
    for domain, keywords in config.DOMAIN_KEYWORDS.items():
        if any(kw in text_l for kw in keywords):
            domains.append(domain)

    levels = []
    for level, keywords in config.LEVEL_KEYWORDS.items():
        if any(kw in text_l for kw in keywords):
            levels.append(level)

    years = _estimate_years(text_l)
    if years is not None:
        if years <= 1 and "Junior" not in levels:
            levels.append("Junior")
        elif 2 <= years <= 4 and "Mid-Level" not in levels:
            levels.append("Mid-Level")

    if not levels:
        levels = ["Junior", "Mid-Level"]

    return CVProfile(
        text=text,
        skills=skills,
        domains=domains,
        levels=levels,
        years_exp=years,
    )


def score_job(profile: CVProfile, job: dict) -> dict:
    """Compute a 0-100 match score between a CVProfile and a job dict."""
    title = str(job.get("title", ""))
    domains_str = str(job.get("domains", ""))
    levels_str = str(job.get("levels", ""))
    snippet = str(job.get("description_snippet", ""))

    job_text_l = f" {title} {domains_str} {snippet} ".lower()
    title_l = title.lower()

    job_domains = {d.strip() for d in domains_str.split(",") if d.strip()}
    job_levels = {l.strip() for l in levels_str.split(",") if l.strip()}
    job_skills = set(_extract_skills(job_text_l))
    cv_skills = set(profile.skills)

    # 1) Domain overlap (max 35 pts)
    matched_domains = sorted(job_domains.intersection(profile.domains))
    if profile.domains:
        domain_score = 35.0 * (len(matched_domains) / max(len(job_domains), 1))
    else:
        domain_score = 15.0 if job_domains else 0.0

    # 2) Skill overlap (max 40 pts)
    matched_skills = sorted(cv_skills.intersection(job_skills))
    if job_skills:
        skill_score = 40.0 * min(len(matched_skills) / max(min(len(job_skills), 6), 1), 1.0)
    else:
        # Fallback if job has no description_snippet yet
        title_hits = [s for s in cv_skills if s in title_l]
        matched_skills = sorted(title_hits)
        skill_score = 40.0 * min(len(title_hits) / 2.0, 1.0)

    # 3) Level fit (max 15 pts)
    if any(lv in job_levels for lv in profile.levels):
        level_score = 15.0
    elif "Unspecified (Non-Senior)" in job_levels:
        level_score = 10.0
    else:
        level_score = 3.0

    # 4) Direct title relevance bonus (max 10 pts)
    title_bonus = 0.0
    for dom in matched_domains:
        if any(kw in title_l for kw in config.DOMAIN_KEYWORDS.get(dom, [])):
            title_bonus = 10.0
            break
    if title_bonus == 0.0 and any(s in title_l for s in cv_skills):
        title_bonus = 7.0

    total = int(round(min(domain_score + skill_score + level_score + title_bonus, 100.0)))

    return {
        "match_score": total,
        "matched_skills": ", ".join(matched_skills[:8]) if matched_skills else "-",
        "matched_domains": ", ".join(matched_domains) if matched_domains else "-",
    }


def recommend_jobs(profile: CVProfile, jobs: list[dict], min_score: int = 20) -> list[dict]:
    """Return jobs annotated with match scores, sorted highest first."""
    ranked = []
    for job in jobs:
        info = score_job(profile, job)
        if info["match_score"] >= min_score:
            merged = dict(job)
            merged.update(info)
            ranked.append(merged)
    ranked.sort(key=lambda x: (-x["match_score"], x.get("company", "").lower(), x.get("title", "").lower()))
    return ranked
