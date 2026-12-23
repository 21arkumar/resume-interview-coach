from pydantic import BaseModel

from app.providers.llm import generate


class Skills(BaseModel):
    skills: list[str]


result = generate(
    "Extract only technical skills explicitly named in the text.",
    "Built REST APIs with FastAPI and PostgreSQL.",
    Skills,
)
print(result.skills)