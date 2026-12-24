import re

from pydantic import BaseModel
from app.providers.llm import generate
from app.modules.matching.schemas import BulletRewrite

ALIAS_GROUPS = [
    {"postgresql", "postgres"},
    {"kubernetes", "k8s"},
    {"aws", "amazon web services"},
]


class JobSkills(BaseModel):
    skills: list[str]


class Suggestion(BaseModel):
    lineIds: list[int]
    rewrite: str
    reason: str
    question: str


class Suggestions(BaseModel):
    rewrites: list[Suggestion]


def extract_skills(job_description: str) -> list[str]:
    result = generate(
        "List the technical skills this job requires, using short names. "
        "Only include skills named in the text.",
        job_description,
        JobSkills,
    )
    unique = {s.strip().lower(): s.strip() for s in result.skills if s.strip()}
    return list(unique.values())


def appears_in(skill: str, text: str) -> bool:
    pattern = rf"(?<!\w){re.escape(skill)}(?!\w)"  # so "Java" doesn't match "JavaScript"
    return re.search(pattern, text, re.IGNORECASE) is not None


def is_in_resume(skill: str, resume_text: str) -> bool:
    names = next((g for g in ALIAS_GROUPS if skill.lower() in g), {skill})
    return any(appears_in(name, resume_text) for name in names)


def ground(s: Suggestion, lines: list[str], missing: list[str]) -> BulletRewrite | None:
    if not s.lineIds or not all(1 <= i <= len(lines) for i in s.lineIds):
        return None  # cites a line that doesn't exist
    original = " ".join(lines[i - 1] for i in s.lineIds)
    if set(re.findall(r"\d+", s.rewrite)) - set(re.findall(r"\d+", original)):
        return None  # invented a number
    if any(is_in_resume(m, s.rewrite) for m in missing):
        return None  # claims a skill you don't have
    if s.rewrite.strip().lower() == original.lower():
        return None  # nothing changed
    
    return BulletRewrite(lineIds=s.lineIds, original=original, rewrite=s.rewrite, reason=s.reason, question=s.question)


def suggest_rewrites(resume: str, job: str, missing: list[str]) -> list[BulletRewrite]:
    lines = [line.strip() for line in resume.splitlines() if line.strip()]
    numbered = "\n".join(f"{i}: {line}" for i, line in enumerate(lines, 1))
    result = generate(
        "Improve up to 3 weak resume bullet points for this job. Cite the line numbers used. "
        "Lead with what the candidate did and keep the same level of responsibility: "
        "'helped' must not become 'led'. No buzzwords. Skip lines that are already strong. "
        "Never add skills, numbers or achievements that are not in the cited lines. "
        "For each, give a one-sentence reason for the change, and ask one question "
        "about a missing detail such as the result, scale or your own role.",
        f"Resume:\n{numbered}\n\nJob:\n{job}",
        Suggestions,
    )
    checked = [ground(s, lines, missing) for s in result.rewrites]
    return [r for r in checked if r]