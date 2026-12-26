from app.modules.matching import service

RESUME = """Built a REST API with FastAPI serving 500 users.
Was responsible for backend things.
Did some work on the database side."""

JOB = "Backend developer with Python, FastAPI and PostgreSQL experience."

real_generate = service.generate


def spy(*args):
    result = real_generate(*args)
    print(result.model_dump_json(indent=2))
    return result


service.generate = spy
print("KEPT:", service.suggest_rewrites(RESUME, JOB, []))