"""
User CRUD operations.
"""
from typing import Optional, List

from sqlalchemy.orm import Session

from app.models.user import User
from app.core.security import get_password_hash, verify_password, check_is_darth_vader
from app.schemas.user import UserCreate, UserUpdate


def get_user(db: Session, user_id: int) -> Optional[User]:
    """
    Get user by ID.
    
    Args:
        db: Database session
        user_id: User ID
        
    Returns:
        Optional[User]: User if found, None otherwise
    """
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_username(db: Session, username: str) -> Optional[User]:
    """
    Get user by username.
    
    Args:
        db: Database session
        username: Username
        
    Returns:
        Optional[User]: User if found, None otherwise
    """
    return db.query(User).filter(User.username == username).first()


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    """
    Get user by email.
    
    Args:
        db: Database session
        email: Email
        
    Returns:
        Optional[User]: User if found, None otherwise
    """
    return db.query(User).filter(User.email == email).first()


def get_user_by_pseudonym(db: Session, pseudonym: str) -> Optional[User]:
    """
    Get user by author pseudonym.
    
    Args:
        db: Database session
        pseudonym: Author pseudonym
        
    Returns:
        Optional[User]: User if found, None otherwise
    """
    return db.query(User).filter(User.author_pseudonym == pseudonym).first()


def get_users(db: Session, skip: int = 0, limit: int = 100) -> List[User]:
    """
    Get users with pagination.
    
    Args:
        db: Database session
        skip: Number of records to skip
        limit: Maximum number of records to return
        
    Returns:
        List[User]: List of users
    """
    return db.query(User).offset(skip).limit(limit).all()


def create_user(db: Session, user: UserCreate) -> User:
    """
    Create new user.
    
    Args:
        db: Database session
        user: User data
        
    Returns:
        User: Created user
    """
    # Check if username is Darth Vader
    if check_is_darth_vader(user.username) or check_is_darth_vader(user.author_pseudonym):
        raise ValueError("Darth Vader is not allowed to publish on Wookie Books")
    
    # Create user
    db_user = User(
        username=user.username,
        email=user.email,
        author_pseudonym=user.author_pseudonym,
        hashed_password=get_password_hash(user.password),
        is_active=user.is_active,
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
    """
    Authenticate user.
    
    Args:
        db: Database session
        username: Username
        password: Password
        
    Returns:
        Optional[User]: User if authenticated, None otherwise
    """
    user = get_user_by_username(db, username)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


def update_user(db: Session, user_id: int, user_update: UserUpdate) -> Optional[User]:
    """
    Update user.
    
    Args:
        db: Database session
        user_id: User ID
        user_update: User update data
        
    Returns:
        Optional[User]: Updated user if found, None otherwise
    """
    db_user = get_user(db, user_id)
    if not db_user:
        return None
    
    # Check if username or pseudonym is Darth Vader
    if (user_update.username and check_is_darth_vader(user_update.username)) or \
       (user_update.author_pseudonym and check_is_darth_vader(user_update.author_pseudonym)):
        raise ValueError("Darth Vader is not allowed to publish on Wookie Books")
    
    # Update user fields if provided
    update_data = user_update.model_dump(exclude_unset=True)
    
    # Hash password if provided
    if "password" in update_data:
        update_data["hashed_password"] = get_password_hash(update_data.pop("password"))
    
    # Update user
    for field, value in update_data.items():
        setattr(db_user, field, value)
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def delete_user(db: Session, user_id: int) -> bool:
    """
    Delete user.
    
    Args:
        db: Database session
        user_id: User ID
        
    Returns:
        bool: True if user was deleted, False otherwise
    """
    db_user = get_user(db, user_id)
    if not db_user:
        return False
    
    db.delete(db_user)
    db.commit()
    return True