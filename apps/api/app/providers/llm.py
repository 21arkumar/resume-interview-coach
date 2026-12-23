from typing import TypeVar

from ollama import Client
from pydantic import BaseModel, ValidationError

from app.config import settings

T = TypeVar("T", bound=BaseModel)

client = Client(host=settings.llm_base_url, timeout=120)


class LLMError(Exception):
    pass


def generate(system: str, user: str, schema: type[T]) -> T:
    for _ in range(2):  # first try + one retry
        response = client.chat(
            model=settings.llm_model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            format=schema.model_json_schema(),
            think=False,
            options={"temperature": 0},
        )
        try:
            return schema.model_validate_json(response.message.content)
        except ValidationError:
            pass
    raise LLMError("The model did not return valid JSON")