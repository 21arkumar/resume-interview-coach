from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, UploadFile
from sqlalchemy.orm import Session
from app.auth import get_current_user_id
from app.db.models import Resume
from app.db.session import get_db
from app.modules.resumes.schemas import ResumeCreate, ResumeCreated
from pypdf.errors import PyPdfError
from app.modules.resumes.pdf import extract_text

MAX_BYTES = 2 * 1024 * 1024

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


@router.post("/upload", response_model=ResumeCreated, status_code=201)
def upload_resume(
    file: UploadFile,
    db: Session = Depends(get_db),
    user_id: UUID = Depends(get_current_user_id),
):
    data = file.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "File is larger than 2 MB")
    try:
        text = extract_text(data)
    except PyPdfError:
        raise HTTPException(422, "Could not read this PDF")
    if not 50 <= len(text) <= 8000:
        raise HTTPException(422, "PDF must contain 50 to 8000 characters of text")

    return create_resume(ResumeCreate(text=text), db, user_id)