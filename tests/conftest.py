"""
Conftest for pytest fixtures.
"""
import pytest
from typing import Generator

# Register custom markers to avoid warnings
def pytest_configure(config):
    """Register custom markers."""
    config.addinivalue_line("markers", "e2e: mark test as end-to-end test")

import sqlalchemy
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Import Base first, then all models to ensure they're registered with Base
from app.db.session import Base, get_db
from app.core.security import create_access_token

# Import all models to ensure they're registered with Base.metadata
from app.models.user import User
from app.models.book import Book

# Import app after all models are registered
from main import app


# Use in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

# Create test engine and keep it in global scope to ensure
# the in-memory database persists throughout the test session
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False},
    # Important to prevent engine disposal
    poolclass=sqlalchemy.pool.StaticPool
)

# Create all tables first
Base.metadata.create_all(bind=engine)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db() -> Generator:
    """
    Create a fresh database for each test.
    
    Yields:
        Session: SQLAlchemy session
    """
    # Create all tables from metadata
    Base.metadata.create_all(bind=engine)
    
    # Create session
    session = TestingSessionLocal()
    
    # Create test users and books
    create_test_data(session)
    
    yield session
    
    # Clean up
    session.close()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db) -> Generator:
    """
    Create a test client.
    
    Args:
        db: Database session
        
    Yields:
        TestClient: FastAPI test client
    """
    def override_get_db():
        try:
            yield db
        finally:
            pass
    
    # Override the get_db dependency
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    # Remove the override
    app.dependency_overrides = {}


@pytest.fixture(scope="function")
def test_user_token(db) -> str:
    """
    Create a token for test user.
    
    Args:
        db: Database session
        
    Returns:
        str: JWT token
    """
    return create_access_token(subject=1)


@pytest.fixture(scope="function")
def test_admin_token(db) -> str:
    """
    Create a token for test admin.
    
    Args:
        db: Database session
        
    Returns:
        str: JWT token
    """
    return create_access_token(subject=2)


def create_test_data(db: sessionmaker) -> None:
    """
    Create test data.
    
    Args:
        db: Database session
    """
    # Create test users
    test_user = User(
        id=1,
        username="test_user",
        email="test@example.com",
        author_pseudonym="Test Author",
        hashed_password="$2b$12$QFvn8TbzFpBaOd2z0JKdGuvO3q1WZ39I5NVrD1PRH7w4pKFTcYGQS",  # password: testpassword
        is_active=True,
    )
    
    test_admin = User(
        id=2,
        username="test_admin",
        email="admin@example.com",
        author_pseudonym="Admin Author",
        hashed_password="$2b$12$QFvn8TbzFpBaOd2z0JKdGuvO3q1WZ39I5NVrD1PRH7w4pKFTcYGQS",  # password: testpassword
        is_active=True,
        is_admin=True,
    )
    
    test_inactive = User(
        id=3,
        username="test_inactive",
        email="inactive@example.com",
        author_pseudonym="Inactive Author",
        hashed_password="$2b$12$QFvn8TbzFpBaOd2z0JKdGuvO3q1WZ39I5NVrD1PRH7w4pKFTcYGQS",  # password: testpassword
        is_active=False,
    )
    
    # Add users
    db.add(test_user)
    db.add(test_admin)
    db.add(test_inactive)
    
    # Create test books
    test_books = [
        Book(
            id=1,
            title="Test Book 1",
            description="Test description 1",
            cover_image="test1.jpg",
            price=19.99,
            author_id=1,  # test_user
        ),
        Book(
            id=2,
            title="Test Book 2",
            description="Test description 2",
            cover_image="test2.jpg",
            price=29.99,
            author_id=1,  # test_user
        ),
        Book(
            id=3,
            title="Admin Book",
            description="Admin book description",
            cover_image="admin.jpg",
            price=39.99,
            author_id=2,  # test_admin
        ),
    ]
    
    # Add books
    for book in test_books:
        db.add(book)
    
    # Commit changes
    db.commit()