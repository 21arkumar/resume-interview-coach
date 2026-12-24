from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_current_user_id
from app.db.models import Match, Resume
from app.db.session import get_db
from app.modules.matching.schemas import MatchCreate, MatchCreated, MatchReport

from app.modules.matching.service import is_in_resume, extract_skills
from app.providers.llm import LLMError

from app.modules.matching.service import suggest_rewrites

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

    try:
        skills = extract_skills(body.jobDescription)
    except LLMError:
        raise HTTPException(status_code=502, detail="The model is unavailable")
    if not skills:
        raise HTTPException(status_code=422, detail="No skills found in the job description")

    matched = [s for s in skills if is_in_resume(s, resume.text)]
    missing = [s for s in skills if s not in matched]

    try:
        rewrites = suggest_rewrites(resume.text, body.jobDescription, missing)
    except LLMError:
        rewrites = []  # still return the skill match

    report = MatchReport(
        coverageScore=len(matched) / (len(matched) + len(missing)),
        matchedSkills=matched,
        missingKeywords=missing,
        bulletRewrites=rewrites,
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