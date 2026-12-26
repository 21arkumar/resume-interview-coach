from uuid import UUID

from pydantic import BaseModel


class InterviewCreate(BaseModel):
    matchId: UUID


class InterviewCreated(BaseModel):
    interviewId: UUID
    turnId: UUID
    question: str