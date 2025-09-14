"""
User schemas for request and response models.
"""
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


# Base User Schema
class UserBase(BaseModel):
    """Base schema for user data."""
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    author_pseudonym: str = Field(..., min_length=2, max_length=100)
    is_active: Optional[bool] = True


# Schema for creating a user
class UserCreate(UserBase):
    """Schema for creating a user."""
    password: str = Field(..., min_length=8)


# Schema for updating a user
class UserUpdate(BaseModel):
    """Schema for updating a user."""
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    email: Optional[EmailStr] = None
    author_pseudonym: Optional[str] = Field(None, min_length=2, max_length=100)
    password: Optional[str] = Field(None, min_length=8)


# Schema for user response
class User(UserBase):
    """Schema for user response."""
    id: int
    
    # Updated to use ConfigDict for Pydantic v2 compatibility
    model_config = {"from_attributes": True}


# Schema for token response
class Token(BaseModel):
    """Schema for token response."""
    access_token: str
    token_type: str = "bearer"


# Schema for token data
class TokenData(BaseModel):
    """Schema for token data."""
    user_id: Optional[int] = None