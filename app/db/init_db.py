"""
Initialize the database with initial data.
"""
import logging

from sqlalchemy.orm import Session

from app.db.session import Base, engine, SessionLocal
from app.models.user import User
from app.models.book import Book
from app.core.security import get_password_hash

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def init_db() -> None:
    """
    Initialize the database with tables and initial data.
    """
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    # Create a new session
    db = SessionLocal()
    
    # Check if initial data is already created
    user = db.query(User).first()
    if user is None:
        create_initial_data(db)
        
    db.close()


def create_initial_data(db: Session) -> None:
    """
    Create initial data in the database.
    
    Args:
        db: Database session
    """
    logger.info("Creating initial data")
    
    # Create users
    users = [
        User(
            username="chewbacca",
            email="chewie@kashyyyk.com",
            author_pseudonym="Mighty Wookiee",
            hashed_password=get_password_hash("wookiee123"),
            is_active=True,
        ),
        User(
            username="lohgarra",
            email="lohgarra@kashyyyk.com",
            author_pseudonym="Forest Tales",
            hashed_password=get_password_hash("wookieebooks"),
            is_active=True,
            is_admin=True,
        ),
        User(
            username="lowbacca",
            email="lowbacca@kashyyyk.com",
            author_pseudonym="Galaxy Explorer",
            hashed_password=get_password_hash("rwaaaaawr"),
            is_active=True,
        ),
    ]
    
    # Add users to database
    for user in users:
        db.add(user)
    
    # Commit to get user IDs
    db.commit()
    
    # Create sample books
    books = [
        Book(
            title="Life on Kashyyyk",
            description="A detailed account of the daily life in the forests of Kashyyyk.",
            cover_image="kashyyyk_cover.jpg",
            price=19.99,
            author_id=1,  # Chewbacca
        ),
        Book(
            title="Wookiee Cooking",
            description="Traditional Wookiee recipes passed down through generations.",
            cover_image="wookiee_cooking.jpg",
            price=24.99,
            author_id=2,  # Lohgarra
        ),
        Book(
            title="Defeating the Empire",
            description="A first-hand account of the rebellion against the Empire.",
            cover_image="rebellion.jpg",
            price=29.99,
            author_id=1,  # Chewbacca
        ),
        Book(
            title="Starship Mechanics",
            description="A comprehensive guide to maintaining and repairing starships.",
            cover_image="mechanics.jpg",
            price=34.99,
            author_id=3,  # Lowbacca
        ),
        Book(
            title="Forest Survival Guide",
            description="Essential skills for surviving in the forests of Kashyyyk.",
            cover_image="survival.jpg",
            price=14.99,
            author_id=2,  # Lohgarra
        ),
    ]
    
    # Add books to database
    for book in books:
        db.add(book)
    
    db.commit()
    logger.info("Initial data created")