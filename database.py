from sqlalchemy import create_engine, Column, Integer, String, Date, Text, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import enum
from datetime import date

DATABASE_URL = "sqlite:///./translations.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class RequestType(enum.Enum):
    TEXT = "text"
    IMAGE = "image"

class Translation(Base):
    __tablename__ = "translations"

    id = Column(Integer, primary_key=True, index=True)
    prompt = Column(Text, nullable=True)
    response = Column(Text, nullable=False)
    request_type = Column(Enum(RequestType), nullable=False)
    timestamp = Column(Date, default=date.today)

class TokenUsage(Base):
    __tablename__ = "token_usage"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, unique=True, default=date.today)
    input_tokens = Column(Integer, default=0)
    output_tokens = Column(Integer, default=0)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_db_and_tables():
    Base.metadata.create_all(bind=engine)
