from fastapi import FastAPI
from app.modules.resumes.router import router as resumes_router
from sqlalchemy import text
from app.db.session import engine

app = FastAPI(title="Resume & Interview Coach API")
app.include_router(resumes_router)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/health/db")
def health_db():
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return {"database": "ok"}