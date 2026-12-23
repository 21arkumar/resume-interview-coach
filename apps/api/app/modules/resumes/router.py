from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth import get_current_user_id
from app.db.models import Resume
from app.db.session import get_db
from app.modules.resumes.schemas import ResumeCreate, ResumeCreated

router = APIRouter(prefix="/api/resumes", tags=["resumes"])


@router.post("", response_model=ResumeCreated, status_code=201)
def create_resume(
    body: ResumeCreate,
    db: Session = Depends(get_db),
    user_id: UUID = Depends(get_current_user_id),
):
    resume = Resume(user_id=user_id, text=body.text)
    db.add(resume)
    db.commit()
    return ResumeCreated(resumeId=str(resume.id))