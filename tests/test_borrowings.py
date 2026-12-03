import pytest
from django.utils import timezone
from rest_framework import status

from borrowings.models import Borrowing


@pytest.mark.django_db
class TestBorrowingEndpoints:
    def test_create_borrowing(self, api_client, regular_user, book):
        """Loan creation test (inventory decreases)"""
        api_client.force_authenticate(user=regular_user)
        data = {
            "book": book.id,
            "expected_return_date": str(
                timezone.now().date() + timezone.timedelta(days=7)
            ),
        }
        response = api_client.post("/api/borrowings/", data)
        assert response.status_code == status.HTTP_201_CREATED

        book.refresh_from_db()
        assert book.inventory == 4
        assert Borrowing.objects.count() == 1

    def test_create_borrowing_zero_inventory(self, api_client, regular_user, book):
        """Test for loan creation when inventory = 0"""
        book.inventory = 0
        book.save()

        api_client.force_authenticate(user=regular_user)
        data = {
            "book": book.id,
            "expected_return_date": str(
                timezone.now().date() + timezone.timedelta(days=7)
            ),
        }
        response = api_client.post("/api/borrowings/", data)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_list_borrowings_regular_user(
        self, api_client, regular_user, admin_user, book
    ):
        """Filtering test: a regular user sees only their own loans"""
        # Creating a loan for an admin and for a regular user
        Borrowing.objects.create(
            user=admin_user,
            book=book,
            expected_return_date=timezone.now().date() + timezone.timedelta(days=7),
        )
        Borrowing.objects.create(
            user=regular_user,
            book=book,
            expected_return_date=timezone.now().date() + timezone.timedelta(days=7),
        )

        api_client.force_authenticate(user=regular_user)
        response = api_client.get("/api/borrowings/")

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]["book"]["title"] == "1984"

    def test_return_borrowing(self, api_client, regular_user, book):
        """Book return test (inventory increases)"""
        api_client.force_authenticate(user=regular_user)

        # Creating a loan
        borrowing = Borrowing.objects.create(
            user=regular_user,
            book=book,
            expected_return_date=timezone.now().date() + timezone.timedelta(days=7),
        )
        book.inventory -= 1
        book.save()

        # Returning the book
        response = api_client.post(f"/api/borrowings/{borrowing.id}/return/")
        assert response.status_code == status.HTTP_200_OK

        borrowing.refresh_from_db()
        book.refresh_from_db()

        assert borrowing.actual_return_date is not None
        assert book.inventory == 5

    def test_return_borrowing_twice(self, api_client, regular_user, book):
        """Double Book Return Test"""
        api_client.force_authenticate(user=regular_user)

        borrowing = Borrowing.objects.create(
            user=regular_user,
            book=book,
            expected_return_date=timezone.now().date() + timezone.timedelta(days=7),
            actual_return_date=timezone.now().date(),
        )

        response = api_client.post(f"/api/borrowings/{borrowing.id}/return/")
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "already been returned" in response.data["error"]

    def test_regular_user_cannot_return_another_users_borrowing(
        self, api_client, regular_user, admin_user, book
    ):
        """A regular user cannot return another user's borrowing."""
        borrowing = Borrowing.objects.create(
            user=admin_user,
            book=book,
            expected_return_date=timezone.now().date() + timezone.timedelta(days=7),
        )

        api_client.force_authenticate(user=regular_user)
        response = api_client.post(f"/api/borrowings/{borrowing.id}/return/")

        assert response.status_code == status.HTTP_404_NOT_FOUND

        borrowing.refresh_from_db()
        assert borrowing.actual_return_date is None

    def test_return_non_existent_borrowing_returns_404(self, api_client, regular_user):
        """Returning a non-existent borrowing returns 404."""
        api_client.force_authenticate(user=regular_user)

        response = api_client.post("/api/borrowings/999999/return/")

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_return_borrowing_increases_inventory_once(
        self, api_client, regular_user, book
    ):
        """Returning a borrowing updates actual_return_date and inventory atomically."""
        borrowing = Borrowing.objects.create(
            user=regular_user,
            book=book,
            expected_return_date=timezone.now().date() + timezone.timedelta(days=7),
        )
        book.inventory = 4
        book.save(update_fields=["inventory"])

        api_client.force_authenticate(user=regular_user)

        first_response = api_client.post(f"/api/borrowings/{borrowing.id}/return/")
        second_response = api_client.post(f"/api/borrowings/{borrowing.id}/return/")

        book.refresh_from_db()
        borrowing.refresh_from_db()

        assert first_response.status_code == status.HTTP_200_OK
        assert second_response.status_code == status.HTTP_400_BAD_REQUEST
        assert borrowing.actual_return_date is not None
        assert book.inventory == 5
