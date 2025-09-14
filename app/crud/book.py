"""
Book CRUD operations.
"""
from typing import Optional, List

from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.models.book import Book
from app.schemas.book import BookCreate, BookUpdate


def get_book(db: Session, book_id: int) -> Optional[Book]:
    """
    Get book by ID.
    
    Args:
        db: Database session
        book_id: Book ID
        
    Returns:
        Optional[Book]: Book if found, None otherwise
    """
    return db.query(Book).filter(Book.id == book_id).first()


def get_books(
    db: Session, 
    skip: int = 0, 
    limit: int = 100, 
    title: Optional[str] = None,
    author_id: Optional[int] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None
) -> List[Book]:
    """
    Get books with search and pagination.
    
    Args:
        db: Database session
        skip: Number of records to skip
        limit: Maximum number of records to return
        title: Filter by title
        author_id: Filter by author ID
        min_price: Filter by minimum price
        max_price: Filter by maximum price
        
    Returns:
        List[Book]: List of books
    """
    query = db.query(Book)
    
    # Apply filters if provided
    if title:
        query = query.filter(Book.title.ilike(f"%{title}%"))
    if author_id:
        query = query.filter(Book.author_id == author_id)
    if min_price is not None:
        query = query.filter(Book.price >= min_price)
    if max_price is not None:
        query = query.filter(Book.price <= max_price)
    
    return query.offset(skip).limit(limit).all()


def search_books(db: Session, query: str, skip: int = 0, limit: int = 100) -> List[Book]:
    """
    Search books by title or description.
    
    Args:
        db: Database session
        query: Search query
        skip: Number of records to skip
        limit: Maximum number of records to return
        
    Returns:
        List[Book]: List of books
    """
    return (
        db.query(Book)
        .filter(
            or_(
                Book.title.ilike(f"%{query}%"),
                Book.description.ilike(f"%{query}%")
            )
        )
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_user_books(db: Session, author_id: int, skip: int = 0, limit: int = 100) -> List[Book]:
    """
    Get books by author.
    
    Args:
        db: Database session
        author_id: Author ID
        skip: Number of records to skip
        limit: Maximum number of records to return
        
    Returns:
        List[Book]: List of books
    """
    return (
        db.query(Book)
        .filter(Book.author_id == author_id)
        .offset(skip)
        .limit(limit)
        .all()
    )


def create_book(db: Session, book: BookCreate, author_id: int) -> Book:
    """
    Create new book.
    
    Args:
        db: Database session
        book: Book data
        author_id: Author ID
        
    Returns:
        Book: Created book
    """
    db_book = Book(
        title=book.title,
        description=book.description,
        price=book.price,
        cover_image=book.cover_image,
        author_id=author_id,
    )
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book


def update_book(db: Session, book_id: int, book_update: BookUpdate) -> Optional[Book]:
    """
    Update book.
    
    Args:
        db: Database session
        book_id: Book ID
        book_update: Book update data
        
    Returns:
        Optional[Book]: Updated book if found, None otherwise
    """
    db_book = get_book(db, book_id)
    if not db_book:
        return None
    
    # Update book fields if provided
    update_data = book_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_book, field, value)
    
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book


def delete_book(db: Session, book_id: int) -> bool:
    """
    Delete book.
    
    Args:
        db: Database session
        book_id: Book ID
        
    Returns:
        bool: True if book was deleted, False otherwise
    """
    db_book = get_book(db, book_id)
    if not db_book:
        return False
    
    db.delete(db_book)
    db.commit()
    return True