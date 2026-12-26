from uuid import UUID

from pydantic import BaseModel, Field


class InterviewCreate(BaseModel):
    matchId: UUID


class InterviewCreated(BaseModel):
    interviewId: UUID
    turnId: UUID
    question: str


class AnswerCreate(BaseModel):
    answer: str = Field(min_length=1, max_length=4000)


class RubricScores(BaseModel):
    accuracy: int = Field(ge=1, le=5)
    depth: int = Field(ge=1, le=5)
    structure: int = Field(ge=1, le=5)


class CommunicationSignals(BaseModel):
    wordCount: int
    hedgingPhrases: list[str]


class TurnEvaluation(BaseModel):
    rubricScores: RubricScores
    communicationSignals: CommunicationSignals
    followUpQuestion: str
    modelAnswerOutline: list[str]