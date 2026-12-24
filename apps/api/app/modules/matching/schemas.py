from uuid import UUID

from pydantic import BaseModel, Field


class MatchCreate(BaseModel):
    resumeId: UUID
    jobDescription: str = Field(min_length=50, max_length=8000)


class BulletRewrite(BaseModel):
    lineIds: list[int]
    original: str
    rewrite: str
    reason: str = ""
    question: str = ""


class MatchReport(BaseModel):
    coverageScore: float = Field(ge=0, le=1)
    matchedSkills: list[str]
    missingKeywords: list[str]
    bulletRewrites: list[BulletRewrite]


class MatchCreated(BaseModel):
    matchId: UUID
    report: MatchReport