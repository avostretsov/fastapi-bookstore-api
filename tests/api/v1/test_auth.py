"""
Tests for authentication endpoints.
"""
from fastapi.testclient import TestClient


def test_login_success(client: TestClient) -> None:
    """
    Test successful login.
    
    Args:
        client: FastAPI test client
    """
    response = client.post(
        "/api/v1/auth/login",
        data={"username": "test_user", "password": "testpassword"},
    )
    
    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


def test_login_invalid_credentials(client: TestClient) -> None:
    """
    Test login with invalid credentials.
    
    Args:
        client: FastAPI test client
    """
    response = client.post(
        "/api/v1/auth/login",
        data={"username": "test_user", "password": "wrongpassword"},
    )
    
    assert response.status_code == 401
    assert "Incorrect username or password" in response.json()["detail"]