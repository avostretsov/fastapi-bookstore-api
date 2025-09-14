"""
Book schemas for request and response models.
"""
from typing import Optional
from pydantic import BaseModel, Field


# Base Book Schema
class BookBase(BaseModel):
    """Base schema for book data."""
    title: str = Field(..., min_length=1, max_length=200)
    description: str
    price: float = Field(..., gt=0)


# Schema for creating a book
class BookCreate(BookBase):
    """Schema for creating a book."""
    cover_image: Optional[str] = None


# Schema for updating a book
class BookUpdate(BaseModel):
    """Schema for updating a book."""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    price: Optional[float] = Field(None, gt=0)
    cover_image: Optional[str] = None


# Schema for book response
class Book(BookBase):
    """Schema for book response."""
    id: int
    author_id: int
    cover_image: Optional[str] = None
    
    # Updated to use ConfigDict for Pydantic v2 compatibility
    model_config = {"from_attributes": True}


# Schema for book response with author details
class BookWithAuthor(Book):
    """Schema for book response with author details."""
    author_pseudonym: str
    
    # Updated to use ConfigDict for Pydantic v2 compatibility
    model_config = {"from_attributes": True}