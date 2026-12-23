from fastapi import FastAPI

app = FastAPI(title="Resume & Interview Coach API")


@app.get("/health")
def health():
    return {"status": "ok"}