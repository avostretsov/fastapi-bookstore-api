"""
Tests for users endpoints.
"""
from fastapi.testclient import TestClient


def test_register_user_success(client: TestClient) -> None:
    """
    Test successful user registration.
    
    Args:
        client: FastAPI test client
    """
    response = client.post(
        "/api/v1/users",
        json={
            "username": "newuser",
            "email": "newuser@example.com",
            "author_pseudonym": "New Author",
            "password": "newpassword"
        },
    )
    
    assert response.status_code == 201
    assert response.json()["username"] == "newuser"
    assert response.json()["email"] == "newuser@example.com"
    assert response.json()["author_pseudonym"] == "New Author"
    assert "id" in response.json()
    assert "password" not in response.json()


def test_register_user_duplicate_username(client: TestClient) -> None:
    """
    Test user registration with duplicate username.
    
    Args:
        client: FastAPI test client
    """
    response = client.post(
        "/api/v1/users",
        json={
            "username": "test_user",  # Already exists
            "email": "unique@example.com",
            "author_pseudonym": "Unique Author",
            "password": "newpassword"
        },
    )
    
    assert response.status_code == 409
    assert "Username already registered" in response.json()["detail"]


def test_register_user_darth_vader(client: TestClient) -> None:
    """
    Test registering as Darth Vader.
    
    Args:
        client: FastAPI test client
    """
    response = client.post(
        "/api/v1/users",
        json={
            "username": "Darth Vader",
            "email": "vader@empire.com",
            "author_pseudonym": "Dark Lord",
            "password": "deathstar"
        },
    )
    
    assert response.status_code == 403
    assert "Darth Vader is not allowed" in response.json()["detail"]


def test_get_current_user(client: TestClient, test_user_token: str) -> None:
    """
    Test getting current user info.
    
    Args:
        client: FastAPI test client
        test_user_token: JWT token for test user
    """
    response = client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {test_user_token}"}
    )
    
    assert response.status_code == 200
    assert response.json()["username"] == "test_user"
    assert response.json()["email"] == "test@example.com"
    assert response.json()["author_pseudonym"] == "Test Author"


def test_update_current_user(client: TestClient, test_user_token: str) -> None:
    """
    Test updating current user info.
    
    Args:
        client: FastAPI test client
        test_user_token: JWT token for test user
    """
    response = client.put(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {test_user_token}"},
        json={
            "email": "updated@example.com",
            "author_pseudonym": "Updated Author"
        },
    )
    
    assert response.status_code == 200
    assert response.json()["username"] == "test_user"  # Unchanged
    assert response.json()["email"] == "updated@example.com"  # Updated
    assert response.json()["author_pseudonym"] == "Updated Author"  # Updated


def test_update_current_user_to_darth_vader(client: TestClient, test_user_token: str) -> None:
    """
    Test updating current user to Darth Vader.
    
    Args:
        client: FastAPI test client
        test_user_token: JWT token for test user
    """
    response = client.put(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {test_user_token}"},
        json={"username": "Darth Vader"},
    )
    
    assert response.status_code == 403
    assert "Darth Vader is not allowed" in response.json()["detail"]


def test_create_user_book(client: TestClient, test_user_token: str) -> None:
    """
    Test creating a book.
    
    Args:
        client: FastAPI test client
        test_user_token: JWT token for test user
    """
    response = client.post(
        "/api/v1/users/me/books",
        headers={"Authorization": f"Bearer {test_user_token}"},
        json={
            "title": "My New Book",
            "description": "This is a great new book!",
            "price": 15.99,
            "cover_image": "newbook.jpg"
        },
    )
    
    assert response.status_code == 201
    assert response.json()["title"] == "My New Book"
    assert response.json()["description"] == "This is a great new book!"
    assert response.json()["price"] == 15.99
    assert response.json()["cover_image"] == "newbook.jpg"
    assert response.json()["author_id"] == 1


def test_delete_user_book(client: TestClient, test_user_token: str) -> None:
    """
    Test deleting (unpublishing) user's book.
    
    Args:
        client: FastAPI test client
        test_user_token: JWT token for test user
    """
    # First check that the book exists
    response = client.get(
        "/api/v1/books/1",
    )
    assert response.status_code == 200
    
    # Delete the book
    response = client.delete(
        "/api/v1/users/me/books/1",
        headers={"Authorization": f"Bearer {test_user_token}"},
    )
    assert response.status_code == 204
    
    # Check that the book is gone
    response = client.get(
        "/api/v1/books/1",
    )
    assert response.status_code == 404


def test_delete_other_user_book(client: TestClient, test_user_token: str) -> None:
    """
    Test deleting another user's book.
    
    Args:
        client: FastAPI test client
        test_user_token: JWT token for test user
    """
    response = client.delete(
        "/api/v1/users/me/books/3",  # Book by test_admin
        headers={"Authorization": f"Bearer {test_user_token}"},
    )
    
    assert response.status_code == 403
    assert "You can only unpublish your own books" in response.json()["detail"]