import pytest
from django.contrib.auth import get_user_model
from rest_framework import status

User = get_user_model()


@pytest.mark.django_db
class TestUserEndpoints:
    def test_duplicate_email_registration_fails(self, api_client, regular_user):
        data = {
            "email": regular_user.email,
            "password": "testpass123",
            "first_name": "Duplicate",
            "last_name": "User",
        }

        response = api_client.post("/api/users/register/", data)

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_login_with_invalid_email_fails(self, api_client):
        data = {
            "email": "missing@test.com",
            "password": "testpass123",
        }

        response = api_client.post("/api/users/token/", data)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_login_with_wrong_password_fails(self, api_client, regular_user):
        data = {
            "email": regular_user.email,
            "password": "wrong-password",
        }

        response = api_client.post("/api/users/token/", data)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_register_user(self, api_client):
        """Test of successful new user registration"""
        data = {
            "email": "newuser@test.com",
            "first_name": "New",
            "last_name": "User",
            "password": "securepassword123",
            "password_confirm": "securepassword123",
        }
        response = api_client.post("/api/users/register/", data)
        assert response.status_code == status.HTTP_201_CREATED
        assert User.objects.filter(email="newuser@test.com").exists()

    def test_register_user_password_mismatch(self, api_client):
        """Registration test with different passwords"""
        data = {
            "email": "newuser2@test.com",
            "first_name": "New",
            "last_name": "User",
            "password": "securepassword123",
            "password_confirm": "wrongpassword",
        }
        response = api_client.post("/api/users/register/", data)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_obtain_token(self, api_client, regular_user):
        """JWT Token Retrieval Test"""
        data = {"email": "user@test.com", "password": "testpass123"}
        response = api_client.post("/api/users/token/", data)
        assert response.status_code == status.HTTP_200_OK
        assert "access" in response.data
        assert "refresh" in response.data

    def test_obtain_token_invalid_credentials(self, api_client, regular_user):
        """Test for obtaining a token with an incorrect password"""
        data = {"email": "user@test.com", "password": "wrongpassword"}
        response = api_client.post("/api/users/token/", data)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_get_me_authenticated(self, api_client, regular_user):
        """Test for retrieving an authorized user's profile"""
        api_client.force_authenticate(user=regular_user)
        response = api_client.get("/api/users/me/")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["email"] == "user@test.com"

    def test_get_me_unauthenticated(self, api_client):
        """Test for retrieving a profile without authorization"""
        response = api_client.get("/api/users/me/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
