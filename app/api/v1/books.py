"""
Books API endpoints.
"""
from typing import Any, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from sqlalchemy.orm import Session

from app.crud.book import get_book, get_books, search_books
from app.db.session import get_db
from app.schemas.book import BookWithAuthor

router = APIRouter(prefix="/books", tags=["books"])


@router.get("", response_model=List[BookWithAuthor])
async def list_books(
    title: Optional[str] = None,
    author_id: Optional[int] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    search: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
) -> Any:
    """
    List books with filters and search.
    
    Args:
        title: Filter by title
        author_id: Filter by author ID
        min_price: Filter by minimum price
        max_price: Filter by maximum price
        search: Search query
        skip: Number of records to skip
        limit: Maximum number of records to return
        db: Database session
        
    Returns:
        List[BookWithAuthor]: List of books
    """
    if search:
        books = search_books(db, search, skip=skip, limit=limit)
    else:
        books = get_books(
            db, 
            skip=skip, 
            limit=limit,
            title=title,
            author_id=author_id,
            min_price=min_price,
            max_price=max_price
        )
    
    # Manually add author_pseudonym to each book
    for book in books:
        book.author_pseudonym = book.author.author_pseudonym
    
    return books


@router.get("/{book_id}", response_model=BookWithAuthor)
async def get_book_by_id(
    book_id: int = Path(..., gt=0),
    db: Session = Depends(get_db),
) -> Any:
    """
    Get book by ID.
    
    Args:
        book_id: Book ID
        db: Database session
        
    Returns:
        BookWithAuthor: Book details
        
    Raises:
        HTTPException: If book is not found
    """
    book = get_book(db, book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found",
        )
    
    # Add author_pseudonym to book
    book.author_pseudonym = book.author.author_pseudonym
    
    return book