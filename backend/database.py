from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

#Create a file named 'enchanted_quill.db' in the backend directory.
SQLALCHEMY_DATABASE_URL = "sqlite:///./enchanted_quill.db"

#Connect_args is needed only for SQLite.
engine= create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()