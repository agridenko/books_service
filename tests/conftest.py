import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from books.models import Book

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def admin_user(db):
    return User.objects.create_user(
        email="admin@test.com",
        password="testpass123",
        first_name="Admin",
        last_name="Test",
        is_staff=True,
    )


@pytest.fixture
def regular_user(db):
    return User.objects.create_user(
        email="user@test.com",
        password="testpass123",
        first_name="Regular",
        last_name="User",
    )


@pytest.fixture
def book(db):
    return Book.objects.create(
        title="1984",
        author="George Orwell",
        cover="HARD",
        inventory=5,
        daily_fee=1.50,
    )
