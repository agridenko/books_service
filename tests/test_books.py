import pytest
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APIClient

from books.models import Book

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def admin_user(db):
    user = User.objects.create_user(
        email="admin@test.com",
        password="testpass123",
        first_name="Admin",
        last_name="Test",
        is_staff=True,
    )
    return user


@pytest.fixture
def regular_user(db):
    user = User.objects.create_user(
        email="user@test.com",
        password="testpass123",
        first_name="Regular",
        last_name="User",
    )
    return user


@pytest.fixture
def book(db):
    return Book.objects.create(
        title="1984",
        author="George Orwell",
        cover="HARD",
        inventory=5,
        daily_fee=1.50,
    )


@pytest.mark.django_db
class TestBookEndpoints:
    def test_list_books_unauthenticated(self, api_client, book):
        """An unauthenticated user can view the list of books."""
        response = api_client.get("/api/books/")
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1

    def test_create_book_as_admin(self, api_client, admin_user):
        """The admin can create books."""
        api_client.force_authenticate(user=admin_user)
        data = {
            "title": "New Book",
            "author": "Author",
            "cover": "SOFT",
            "inventory": 10,
            "daily_fee": 2.00,
        }
        response = api_client.post("/api/books/", data)
        assert response.status_code == status.HTTP_201_CREATED
        assert Book.objects.count() == 1

    def test_create_book_as_regular_user_forbidden(self, api_client, regular_user):
        """A regular user cannot create books."""
        api_client.force_authenticate(user=regular_user)
        data = {
            "title": "New Book",
            "author": "Author",
            "cover": "SOFT",
            "inventory": 10,
            "daily_fee": 2.00,
        }
        response = api_client.post("/api/books/", data)
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_update_book_as_admin(self, api_client, admin_user, book):
        """The admin can update books."""
        api_client.force_authenticate(user=admin_user)
        data = {"title": "Updated Book"}
        response = api_client.patch(f"/api/books/{book.id}/", data)
        assert response.status_code == status.HTTP_200_OK
        book.refresh_from_db()
        assert book.title == "Updated Book"

    def test_delete_book_as_admin(self, api_client, admin_user, book):
        """The admin can delete books."""
        api_client.force_authenticate(user=admin_user)
        response = api_client.delete(f"/api/books/{book.id}/")
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert Book.objects.count() == 0
