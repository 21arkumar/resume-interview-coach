from pydantic import BaseModel, Field


class ResumeCreate(BaseModel):
    text: str = Field(min_length=50, max_length=20000)


class ResumeCreated(BaseModel):
    resumeId: str