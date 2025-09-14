"""
Tests for books endpoints.
"""
from fastapi.testclient import TestClient


def test_list_books(client: TestClient) -> None:
    """
    Test listing books.
    
    Args:
        client: FastAPI test client
    """
    response = client.get("/api/v1/books")
    
    assert response.status_code == 200
    assert isinstance(response.json(), list)
    assert len(response.json()) == 3  # Three books in test data
    
    # Check book fields
    book = response.json()[0]
    assert "id" in book
    assert "title" in book
    assert "description" in book
    assert "price" in book
    assert "cover_image" in book
    assert "author_id" in book
    assert "author_pseudonym" in book


def test_list_books_with_filter(client: TestClient) -> None:
    """
    Test listing books with filter.
    
    Args:
        client: FastAPI test client
    """
    response = client.get("/api/v1/books?title=Test Book 1")
    
    assert response.status_code == 200
    assert isinstance(response.json(), list)
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Test Book 1"


def test_list_books_with_price_filter(client: TestClient) -> None:
    """
    Test listing books with price filter.
    
    Args:
        client: FastAPI test client
    """
    response = client.get("/api/v1/books?min_price=25&max_price=35")
    
    assert response.status_code == 200
    assert isinstance(response.json(), list)
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Test Book 2"
    assert 25 <= response.json()[0]["price"] <= 35


def test_list_books_with_search(client: TestClient) -> None:
    """
    Test searching books.
    
    Args:
        client: FastAPI test client
    """
    response = client.get("/api/v1/books?search=Admin")
    
    assert response.status_code == 200
    assert isinstance(response.json(), list)
    assert len(response.json()) == 1
    assert "Admin" in response.json()[0]["title"]


def test_get_book_by_id_success(client: TestClient) -> None:
    """
    Test getting book by ID.
    
    Args:
        client: FastAPI test client
    """
    response = client.get("/api/v1/books/1")
    
    assert response.status_code == 200
    assert response.json()["id"] == 1
    assert response.json()["title"] == "Test Book 1"
    assert response.json()["author_pseudonym"] == "Test Author"


def test_get_book_by_id_not_found(client: TestClient) -> None:
    """
    Test getting book by ID that does not exist.
    
    Args:
        client: FastAPI test client
    """
    response = client.get("/api/v1/books/999")
    
    assert response.status_code == 404
    assert "Book not found" in response.json()["detail"]