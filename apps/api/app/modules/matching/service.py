import re

from pydantic import BaseModel

from app.providers.llm import generate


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