from rest_framework import serializers
from django.utils import timezone
from .models import Borrowing
from books.models import Book
from books.serializers import BookSerializer


class BorrowingListSerializer(serializers.ModelSerializer):
    """Serializer for a list of loans with detailed information about the book"""
    book = BookSerializer(read_only=True)
    is_active = serializers.BooleanField(read_only=True)

    class Meta:
        model = Borrowing
        fields = (
            "id",
            "borrow_date",
            "expected_return_date",
            "actual_return_date",
            "book",
            "is_active",
        )


class BorrowingDetailSerializer(serializers.ModelSerializer):
    """Serializer for the loan detail view"""
    book = BookSerializer(read_only=True)
    is_active = serializers.BooleanField(read_only=True)

    class Meta:
        model = Borrowing
        fields = (
            "id",
            "borrow_date",
            "expected_return_date",
            "actual_return_date",
            "book",
            "user",
            "is_active",
        )


class BorrowingCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a new loan"""

    class Meta:
        model = Borrowing
        fields = (
            "id",
            "borrow_date",
            "expected_return_date",
            "book"
        )
        read_only_fields = ("id", "borrow_date")

    def validate_book(self, value):
        """Checking if the book is in stock"""
        if value.inventory <= 0:
            raise serializers.ValidationError(
                "This book is not available for borrowing (inventory is 0)."
            )
        return value

    def validate_expected_return_date(self, value):
        """We verify that the return date is not in the past."""
        if value < timezone.now().date():
            raise serializers.ValidationError(
                "Expected return date cannot be in the past."
            )
        return value

    def create(self, validated_data):
        """Create a loan and reduce the book inventory."""
        book = validated_data["book"]

        # Reduce inventory by 1
        book.inventory -= 1
        book.save()

        # Creating a loan
        borrowing = Borrowing.objects.create(
            book=book,
            expected_return_date=validated_data["expected_return_date"],
            user=self.context["request"].user
        )

        return borrowing
