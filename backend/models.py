from sqlalchemy import Column, Integer, String, Float
from database import Base
from pydantic import BaseModel, Field

# --- DATABASE TABLE DEFINITION (SQLAlchemy) ---
class BookDB(Base):
    __tablename__ = "books"

    # Matches "Database Schema" from your Doc
    isbn = Column(String, primary_key=True, index=True)
    title = Column(String)
    author = Column(String)
    price = Column(Float)
    quantity = Column(Integer, default=0)

# --- API DATA CONTRACTS (Pydantic) ---
class BookBase(BaseModel):
    isbn: str = Field(..., description="Unique identifier")
    title: str
    author: str
    price: float
    quantity: int = Field(default=0)

class BookCreate(BookBase):
    pass

class Book(BookBase):
    class Config:
        from_attributes = True