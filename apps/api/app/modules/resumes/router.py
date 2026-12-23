from uuid import uuid4

from fastapi import APIRouter

from app.modules.resumes.schemas import ResumeCreate, ResumeCreated

router = APIRouter(prefix="/api/resumes", tags=["resumes"])

# Temporary storage: cleared whenever the server restarts
resumes: dict[str, str] = {}


@router.post("", response_model=ResumeCreated, status_code=201)
def create_resume(body: ResumeCreate):
    resume_id = str(uuid4())
    resumes[resume_id] = body.text
    return ResumeCreated(resumeId=resume_id)