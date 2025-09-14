"""
Schemas package initialization.
"""
from app.schemas.user import UserBase, UserCreate, UserUpdate, User, Token, TokenData
from app.schemas.book import BookBase, BookCreate, BookUpdate, Book, BookWithAuthor