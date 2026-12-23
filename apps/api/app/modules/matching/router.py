from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_current_user_id
from app.db.models import Match, Resume
from app.db.session import get_db
from app.modules.matching.schemas import MatchCreate, MatchCreated, MatchReport

router = APIRouter(prefix="/api/matches", tags=["matches"])


@router.post("", response_model=MatchCreated, status_code=201)
def create_match(
    body: MatchCreate,
    db: Session = Depends(get_db),
    user_id: UUID = Depends(get_current_user_id),
):
    resume = db.get(Resume, body.resumeId)
    if resume is None or resume.user_id != user_id:
        raise HTTPException(status_code=404, detail="Resume not found")

    matched, missing = ["Python"], ["Docker"]  # mock data
    report = MatchReport(
        coverageScore=len(matched) / (len(matched) + len(missing)),
        matchedSkills=matched,
        missingKeywords=missing,
        bulletRewrites=[],
    )
    match = Match(
        user_id=user_id,
        resume_id=resume.id,
        job_description=body.jobDescription,
        report=report.model_dump(),
    )
    db.add(match)
    db.commit()
    return MatchCreated(matchId=match.id, report=report)