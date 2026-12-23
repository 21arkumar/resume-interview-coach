from sqlalchemy import create_engine

from app.config import settings

from sqlalchemy.orm import sessionmaker

engine = create_engine(settings.database_url)

SessionLocal = sessionmaker(engine)

def get_db():
    with SessionLocal() as session:
        yield session