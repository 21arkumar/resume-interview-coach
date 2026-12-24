import re

from pydantic import BaseModel

from app.providers.llm import generate

ALIAS_GROUPS = [
    {"postgresql", "postgres"},
    {"kubernetes", "k8s"},
    {"aws", "amazon web services"},
]


class JobSkills(BaseModel):
    skills: list[str]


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