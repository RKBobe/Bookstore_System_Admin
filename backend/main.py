from fastapi import FastAPI, HTTPException, status, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional

# Import the database setup
from database import engine, SessionLocal, Base
from models import Book, BookCreate, BookDB

# Create the tables in the database file (enchanted_quill.db)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Enchanted Quill API")

# --- CORS SETUP ---
# This allows your React Frontend (on port 3000 or 3001) to talk to this Backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3001"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency to get a Database Session for each request
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- API ENDPOINTS ---

@app.get("/api/books", response_model=List[Book])
def get_books(search: Optional[str] = None, db: Session = Depends(get_db)):
    """Retrieves list of all books. Optional search filter for title or author."""
    query = db.query(BookDB)
    if search:
        search_lower = f"%{search}%"
        # Search by title OR author (case insensitive)
        query = query.filter(
            (BookDB.title.ilike(search_lower)) | (BookDB.author.ilike(search_lower))
        )
    return query.all()

@app.get("/api/books/{isbn}", response_model=Book)
def get_book_by_isbn(isbn: str, db: Session = Depends(get_db)):
    """Retrieves a single book by its ISBN."""
    book = db.query(BookDB).filter(BookDB.isbn == isbn).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book

@app.post("/api/books", response_model=Book, status_code=status.HTTP_201_CREATED)
def create_book(book: BookCreate, db: Session = Depends(get_db)):
    """Creates a new book."""
    # Check if ISBN already exists
    existing_book = db.query(BookDB).filter(BookDB.isbn == book.isbn).first()
    if existing_book:
        raise HTTPException(status_code=400, detail="ISBN already exists")
    
    # Create new DB record
    new_book = BookDB(**book.dict())
    db.add(new_book)
    db.commit()
    db.refresh(new_book)
    return new_book

@app.put("/api/books/{isbn}", response_model=Book)
def update_book(isbn: str, book_update: BookCreate, db: Session = Depends(get_db)):
    """Updates an existing book."""
    existing_book = db.query(BookDB).filter(BookDB.isbn == isbn).first()
    if not existing_book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    # Update fields
    existing_book.title = book_update.title
    existing_book.author = book_update.author
    existing_book.price = book_update.price
    existing_book.quantity = book_update.quantity
    
    db.commit()
    db.refresh(existing_book)
    return existing_book

@app.delete("/api/books/{isbn}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book(isbn: str, db: Session = Depends(get_db)):
    """Deletes a book by its ISBN."""
    existing_book = db.query(BookDB).filter(BookDB.isbn == isbn).first()
    if not existing_book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    db.delete(existing_book)
    db.commit()
    return

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)