from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_current_user_id
from app.db.models import Interview, Match, Resume, Turn
from app.db.session import get_db
from app.modules.interviews.schemas import InterviewCreate, InterviewCreated
from app.modules.interviews.service import first_question
from app.providers.llm import LLMError

router = APIRouter(prefix="/api/interviews", tags=["interviews"])


@router.post("", response_model=InterviewCreated, status_code=201)
def create_interview(
    body: InterviewCreate,
    db: Session = Depends(get_db),
    user_id: UUID = Depends(get_current_user_id),
):
    match = db.get(Match, body.matchId)
    if match is None or match.user_id != user_id:
        raise HTTPException(404, "Match not found")
    resume = db.get(Resume, match.resume_id)
    try:
        question = first_question(resume.text, match.report)
    except LLMError:
        raise HTTPException(502, "The model is unavailable")

    interview = Interview(user_id=user_id, match_id=match.id)
    db.add(interview)
    db.flush()  # gives the interview its ID before the turn needs it
    turn = Turn(user_id=user_id, interview_id=interview.id, position=1, question=question)
    db.add(turn)
    db.commit()
    return InterviewCreated(interviewId=interview.id, turnId=turn.id, question=question)