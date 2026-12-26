from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import get_current_user_id
from app.db.models import Interview, Match, Resume, Turn
from app.db.session import get_db
from app.modules.interviews.schemas import (
    AnswerCreate,
    InterviewCreate,
    InterviewCreated,
    TurnEvaluation,
)
from app.modules.interviews.service import evaluate, first_question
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


@router.post("/{interview_id}/turns", response_model=TurnEvaluation)
def answer_turn(
    interview_id: UUID,
    body: AnswerCreate,
    db: Session = Depends(get_db),
    user_id: UUID = Depends(get_current_user_id),
):
    turn = db.scalars(
        select(Turn).where(
            Turn.interview_id == interview_id,
            Turn.user_id == user_id,
            Turn.answer.is_(None),
        )
    ).first()
    if turn is None:
        raise HTTPException(404, "No open question for this interview")
    try:
        evaluation = evaluate(turn.question, body.answer)
    except LLMError:
        raise HTTPException(502, "The model is unavailable")

    turn.answer = body.answer
    turn.evaluation = evaluation.model_dump()
    db.commit()
    return evaluation