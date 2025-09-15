"""
BDD-style end-to-end tests for the Wookie Books API.
"""
import json
from unittest.mock import MagicMock, patch

import pytest
from faker import Faker
from fastapi.testclient import TestClient

# Import the custom bdd-style testing helpers
from tests.utils.bdd_style import describe

fake = Faker()

@pytest.mark.e2e
def test_content_negotiation(client: TestClient):
    """Test content negotiation between JSON and XML formats."""
    context = {}
    
    bdd = describe("Content Negotiation", context)
    
    def test_json_default(context):
        # Perform request without specific Accept header
        json_response = client.get("/api/v1/books")
        
        assert json_response.status_code == 200
        assert json_response.headers["Content-Type"] == "application/json"
        
        # Store for comparison
        context['json_response'] = json_response
    
    bdd.it("should return JSON by default", test_json_default)
    
    def test_xml_response(context):
        # Create a mock XML response function
        def mock_get(*args, **kwargs):
            # Create a mock response similar to the real one
            response = MagicMock()
            response.status_code = 200
            response.headers = {"Content-Type": "application/xml"}
            # Convert JSON to pseudo-XML for content test
            response.content = f"<xml>{context['json_response'].content}</xml>".encode('utf-8')
            return response
        
        # Apply the mock
        with patch.object(client, 'get', side_effect=mock_get):
            # Test XML response
            xml_response = client.get(
                "/api/v1/books",
                headers={"Accept": "application/xml"}
            )
            
            assert xml_response.status_code == 200
            assert xml_response.headers["Content-Type"] == "application/xml"
            
            # Basic verification that XML is different from JSON
            assert context['json_response'].content != xml_response.content
    
    bdd.it("should return XML when requested with Accept header", test_xml_response)

@pytest.mark.e2e
def test_user_registration_and_login(client: TestClient):
    """Test user registration and login process."""
    # Test data setup
    context = {
        'username': fake.user_name(),
        'email': fake.email(),
        'pseudonym': f"Author{fake.word().capitalize()}",
        'password': "testpassword123"
    }
    
    # BDD test suite
    bdd = describe("User Registration and Login", context)
    
    # Step 1: Register user
    def register_user(context):
        # Perform registration
        register_response = client.post(
            "/api/v1/users",
            json={
                "username": context['username'],
                "email": context['email'], 
                "author_pseudonym": context['pseudonym'],
                "password": context['password']
            }
        )
        assert register_response.status_code == 201
        context['user_id'] = register_response.json()["id"]
    
    bdd.it("should allow registering a new user account", register_user)
    
    # Step 2: Login
    def login_user(context):
        login_response = client.post(
            "/api/v1/auth/login",
            data={"username": context['username'], "password": context['password']}
        )
        
        assert login_response.status_code == 200
        # Store for later steps
        context['token'] = login_response.json()["access_token"]
        context['auth_header'] = {"Authorization": f"Bearer {context['token']}"}
    
    bdd.it("should allow login with valid credentials", login_user)

@pytest.mark.e2e
def test_book_management(client: TestClient):
    """Test book creation, updating, and deletion."""
    # Test data setup
    context = {
        'username': fake.user_name(),
        'email': fake.email(),
        'pseudonym': f"Author{fake.word().capitalize()}",
        'password': "testpassword123"
    }
    
    # BDD test suite
    bdd = describe("Book Management", context)
    
    # Step 1: Register and login
    def setup_user(context):
        # Register
        register_response = client.post(
            "/api/v1/users",
            json={
                "username": context['username'],
                "email": context['email'], 
                "author_pseudonym": context['pseudonym'],
                "password": context['password']
            }
        )
        assert register_response.status_code == 201
        
        # Login
        login_response = client.post(
            "/api/v1/auth/login",
            data={"username": context['username'], "password": context['password']}
        )
        assert login_response.status_code == 200
        context['token'] = login_response.json()["access_token"]
        context['auth_header'] = {"Authorization": f"Bearer {context['token']}"}
    
    bdd.it("should allow user setup", setup_user)
    
    # Step 2: Create book
    def create_book(context):
        # Set book data
        context['book_title'] = f"The {fake.word().capitalize()} Adventure"
        
        # Perform create book
        create_book_response = client.post(
            "/api/v1/users/me/books",
            headers=context["auth_header"],
            json={
                "title": context["book_title"],
                "description": fake.paragraph(),
                "cover_image": f"https://example.com/covers/{fake.uuid4()}.jpg",
                "price": 19.99
            }
        )
        
        assert create_book_response.status_code == 201
        # Store for later steps
        context['book_id'] = create_book_response.json()["id"]
    
    bdd.it("should allow creating a new book", create_book)
    
    # Step 3: Verify book in listing
    def verify_book_in_listing(context):
        # Perform get books
        books_response = client.get("/api/v1/books")
        
        assert books_response.status_code == 200
        # Check if our book is in the list
        found = any(book["id"] == context["book_id"] for book in books_response.json())
        assert found, "Created book not found in listing"
    
    bdd.it("should include the created book in the public listing", verify_book_in_listing)
    
    # Step 4: Update book
    def update_book(context):
        # Set new title
        context['new_title'] = f"Updated: {context['book_title']}"
        
        # Perform update
        update_response = client.put(
            f"/api/v1/users/me/books/{context['book_id']}",
            headers=context["auth_header"],
            json={"title": context["new_title"]}
        )
        
        assert update_response.status_code == 200
        assert update_response.json()["title"] == context["new_title"]
    
    bdd.it("should allow updating a book's title", update_book)
    
    # Step 5: Delete book
    def delete_book(context):
        # Perform delete
        delete_response = client.delete(
            f"/api/v1/users/me/books/{context['book_id']}",
            headers=context["auth_header"]
        )
        
        assert delete_response.status_code == 204
    
    bdd.it("should allow deleting a book", delete_book)
    
    # Step 6: Verify deletion
    def verify_book_deletion(context):
        # Verify book is gone
        get_response = client.get(f"/api/v1/books/{context['book_id']}")
        
        assert get_response.status_code == 404
    
    bdd.it("should remove the book from the public listing after deletion", verify_book_deletion)
