from fastapi import FastAPI

from app.modules.resumes.router import router as resumes_router

app = FastAPI(title="Resume & Interview Coach API")
app.include_router(resumes_router)

@app.get("/health")
def health():
    return {"status": "ok"}