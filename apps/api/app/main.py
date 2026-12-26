from fastapi import FastAPI
from app.modules.resumes.router import router as resumes_router
from sqlalchemy import text
from app.db.session import engine
from app.modules.matching.router import router as matching_router
from fastapi.middleware.cors import CORSMiddleware
from app.modules.interviews.router import router as interviews_router



app = FastAPI(title="Resume & Interview Coach API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(resumes_router)

app.include_router(interviews_router)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/health/db")
def health_db():
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return {"database": "ok"}

app.include_router(matching_router)