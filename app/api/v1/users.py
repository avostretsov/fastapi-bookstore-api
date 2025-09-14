"""
Users API endpoints, including user registration and user book management.
"""
from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy.orm import Session

from app.core.security import check_is_active, get_current_user, check_is_darth_vader
from app.crud.user import get_user, create_user, update_user, delete_user
from app.crud.book import (
    get_book, get_user_books, create_book, update_book, delete_book
)
from app.db.session import get_db
from app.models.user import User
from app.schemas.user import UserCreate, User as UserSchema, UserUpdate
from app.schemas.book import BookCreate, Book as BookSchema, BookUpdate

router = APIRouter(prefix="/users", tags=["users"])


@router.post("", response_model=UserSchema, status_code=status.HTTP_201_CREATED)
async def register_user(
    user_in: UserCreate, db: Session = Depends(get_db)
) -> Any:
    """
    Register a new user.
    
    Args:
        user_in: User data
        db: Database session
        
    Returns:
        UserSchema: Created user
        
    Raises:
        HTTPException: If username or email is already registered or if user is Darth Vader
    """
    # Check if username is already registered
    user = db.query(User).filter(User.username == user_in.username).first()
    if user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already registered"
        )
    
    # Check if email is already registered
    user = db.query(User).filter(User.email == user_in.email).first()
    if user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )
    
    # Check if pseudonym is already registered
    user = db.query(User).filter(User.author_pseudonym == user_in.author_pseudonym).first()
    if user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Author pseudonym already registered"
        )
    
    # Check if user is Darth Vader
    if check_is_darth_vader(user_in.username) or check_is_darth_vader(user_in.author_pseudonym):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Darth Vader is not allowed to publish on Wookie Books"
        )
    
    # Create user
    try:
        user = create_user(db=db, user=user_in)
        return user
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/me", response_model=UserSchema)
async def get_current_user_info(
    current_user: User = Depends(check_is_active),
) -> Any:
    """
    Get current user info.
    
    Args:
        current_user: Current user
        
    Returns:
        UserSchema: Current user
    """
    return current_user


@router.put("/me", response_model=UserSchema)
async def update_current_user_info(
    user_in: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_is_active),
) -> Any:
    """
    Update current user info.
    
    Args:
        user_in: User update data
        db: Database session
        current_user: Current user
        
    Returns:
        UserSchema: Updated user
        
    Raises:
        HTTPException: If username, email, or pseudonym is already taken or if user is Darth Vader
    """
    # Check if username is already taken
    if user_in.username and user_in.username != current_user.username:
        user = db.query(User).filter(User.username == user_in.username).first()
        if user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Username already registered"
            )
    
    # Check if email is already taken
    if user_in.email and user_in.email != current_user.email:
        user = db.query(User).filter(User.email == user_in.email).first()
        if user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered"
            )
    
    # Check if pseudonym is already taken
    if user_in.author_pseudonym and user_in.author_pseudonym != current_user.author_pseudonym:
        user = db.query(User).filter(User.author_pseudonym == user_in.author_pseudonym).first()
        if user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Author pseudonym already registered"
            )
    
    # Check if user is trying to change to Darth Vader
    if (user_in.username and check_is_darth_vader(user_in.username)) or \
       (user_in.author_pseudonym and check_is_darth_vader(user_in.author_pseudonym)):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Darth Vader is not allowed to publish on Wookie Books"
        )
    
    # Update user
    try:
        user = update_user(db=db, user_id=current_user.id, user_update=user_in)
        return user
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
async def delete_current_user(
    db: Session = Depends(get_db),
    current_user: User = Depends(check_is_active),
) -> None:
    """
    Delete current user.
    
    Args:
        db: Database session
        current_user: Current user
        
    Returns:
        None
        
    Raises:
        HTTPException: If user could not be deleted
    """
    success = delete_user(db=db, user_id=current_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete user"
        )


# Book endpoints for authenticated users

@router.get("/me/books", response_model=List[BookSchema])
async def get_current_user_books(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_is_active),
) -> Any:
    """
    Get current user's books.
    
    Args:
        skip: Number of records to skip
        limit: Maximum number of records to return
        db: Database session
        current_user: Current user
        
    Returns:
        List[BookSchema]: List of books
    """
    return get_user_books(db=db, author_id=current_user.id, skip=skip, limit=limit)


@router.post("/me/books", response_model=BookSchema, status_code=status.HTTP_201_CREATED)
async def create_user_book(
    book_in: BookCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_is_active),
) -> Any:
    """
    Create a new book for current user.
    
    Args:
        book_in: Book data
        db: Database session
        current_user: Current user
        
    Returns:
        BookSchema: Created book
    """
    # Make sure the user is not Darth Vader (double-check)
    if check_is_darth_vader(current_user.username) or check_is_darth_vader(current_user.author_pseudonym):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Darth Vader is not allowed to publish on Wookie Books"
        )
    
    return create_book(db=db, book=book_in, author_id=current_user.id)


@router.put("/me/books/{book_id}", response_model=BookSchema)
async def update_user_book(
    book_in: BookUpdate,
    book_id: int = Path(..., gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(check_is_active),
) -> Any:
    """
    Update current user's book.
    
    Args:
        book_in: Book update data
        book_id: Book ID
        db: Database session
        current_user: Current user
        
    Returns:
        BookSchema: Updated book
        
    Raises:
        HTTPException: If book is not found or does not belong to current user
    """
    book = get_book(db=db, book_id=book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )
    
    if book.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own books"
        )
    
    return update_book(db=db, book_id=book_id, book_update=book_in)


@router.delete("/me/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user_book(
    book_id: int = Path(..., gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(check_is_active),
) -> None:
    """
    Unpublish (delete) current user's book.
    
    Args:
        book_id: Book ID
        db: Database session
        current_user: Current user
        
    Returns:
        None
        
    Raises:
        HTTPException: If book is not found, does not belong to current user, or could not be deleted
    """
    book = get_book(db=db, book_id=book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )
    
    if book.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only unpublish your own books"
        )
    
    success = delete_book(db=db, book_id=book_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to unpublish book"
        )