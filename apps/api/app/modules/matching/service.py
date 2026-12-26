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
    problem: str      # what is wrong, or "none"
    isWeak: bool      # decided before writing any rewrite
    rewrite: str
    reason: str
    question: str


class Suggestions(BaseModel):
    rewrites: list[Suggestion]


class Review(BaseModel):
    lineIds: list[int]
    problem: str
    isWeak: bool
    question: str


class Reviews(BaseModel):
    reviews: list[Review]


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
    lines = merge_wrapped([l.strip() for l in resume.splitlines() if l.strip()])
    numbered = "\n".join(f"{i}: {line}" for i, line in enumerate(lines, 1))
    result = generate(
        "Review each experience and project bullet. It is weak only if it is vague "
        "about what the candidate did. For each, state the problem and set isWeak. "
        "If weak, ask one open question to learn the facts. Do not assume any "
        "technology or result.",
        f"Resume:\n{numbered}\n\nJob:\n{job}",
        Reviews,
    )
    return [
        BulletRewrite(lineIds=r.lineIds, original=" ".join(lines[i - 1] for i in r.lineIds),
                      rewrite="", reason=r.problem, question=r.question)
        for r in result.reviews
        if r.isWeak and r.lineIds and all(1 <= i <= len(lines) for i in r.lineIds)
        ][:3]


def merge_wrapped(lines: list[str]) -> list[str]:
    merged: list[str] = []
    for line in lines:
        prev = merged[-1] if merged else ""
        unfinished = prev and not prev.endswith((".", "!", "?", ":"))
        continues = line[0].islower() or prev.endswith((",", " and", " with", " for", " to", " of"))
        if unfinished and continues:
            merged[-1] = f"{prev} {line}"
        else:
            merged.append(line)
    return merged