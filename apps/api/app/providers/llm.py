from typing import TypeVar
from ollama import Client
from pydantic import BaseModel, ValidationError
import httpx
from ollama import Client, ResponseError

from app.config import settings

T = TypeVar("T", bound=BaseModel)

client = Client(host=settings.llm_base_url, timeout=120)


class LLMError(Exception):
    pass


def generate(system: str, user: str, schema: type[T]) -> T:
    for _ in range(2):  # first try + one retry
        try:    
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
        except (ConnectionError, ResponseError, httpx.HTTPError) as error:
            raise LLMError("Could not reach the model") from error
        
        try:
            return schema.model_validate_json(response.message.content)
        except ValidationError:
            pass
    raise LLMError("The model did not return valid JSON")