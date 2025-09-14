"""
Book model module.
"""
from sqlalchemy import Column, Integer, String, Float, ForeignKey, Text
from sqlalchemy.orm import relationship

from app.db.session import Base


class Book(Base):
    """Book model representing books in the system."""
    __tablename__ = "books"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    description = Column(Text)
    cover_image = Column(String)  # Path to cover image
    price = Column(Float)
    
    # Foreign key to user
    author_id = Column(Integer, ForeignKey("users.id"))
    
    # Relationship to user
    author = relationship("User", back_populates="books")
    
    def __repr__(self):
        """String representation of the book."""
        return f"<Book {self.title} by author_id {self.author_id}>"