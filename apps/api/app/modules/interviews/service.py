from pydantic import BaseModel

from app.providers.llm import generate


class Question(BaseModel):
    question: str


def first_question(resume: str, report: dict) -> str:
    if report["matchedSkills"]:
        skill = report["matchedSkills"][0]
        style = "Ask how they used it, based on the resume."
    else:
        skill = report["missingKeywords"][0]
        style = "The resume does not show it. Ask how they would approach it."
    result = generate(
        f"You are a technical interviewer. Ask one short question about {skill}. "
        f"{style} Do not assume anything the resume does not say.",
        resume,
        Question,
    )
    return result.question