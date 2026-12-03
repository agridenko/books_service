from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter
from rest_framework.response import Response

from borrowings.models import Borrowing
from borrowings.serializers import (
    BorrowingCreateSerializer,
    BorrowingDetailSerializer,
    BorrowingListSerializer,
)
from borrowings.tasks import send_new_borrowing_notification


class BorrowingViewSet(viewsets.ModelViewSet):
    """
    ViewSet for viewing a list of loans and loan details.
    - Accessible only to authorized users
    - Non-admin users can see only their own loans
    - Admin users can see all loans
    """

    queryset = Borrowing.objects.select_related("book", "user")
    permission_classes = (permissions.IsAuthenticated,)
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ["user", "actual_return_date"]
    http_method_names = ["get", "post"]

    def get_serializer_class(self):
        if self.action == "list":
            return BorrowingListSerializer
        if self.action == "create":
            return BorrowingCreateSerializer
        return BorrowingDetailSerializer

    def get_queryset(self):
        """
        Queryset filtering:
        - Non-admin sees only their loans
        - Admin can filter by user_id
        - is_active filter for active loans
        """
        user = self.request.user
        queryset = Borrowing.objects.select_related("book", "user")

        # Non-admins see only their own loans.
        if not user.is_staff:
            queryset = queryset.filter(user=user)

        # Filter by user_id (for admins only)
        user_id = self.request.query_params.get("user_id")
        if user_id and user.is_staff:
            queryset = queryset.filter(user_id=user_id)

        # is_active filter
        is_active = self.request.query_params.get("is_active")
        if is_active is not None:
            if is_active.lower() == "true":
                queryset = queryset.filter(actual_return_date__isnull=True)
            elif is_active.lower() == "false":
                queryset = queryset.filter(actual_return_date__isnull=False)

        return queryset

    def perform_create(self, serializer):
        borrowing = serializer.save()

        transaction.on_commit(lambda: send_new_borrowing_notification(borrowing.id))

    @action(detail=True, methods=["post"], url_path="return")
    def return_borrowing(self, request, pk=None):
        with transaction.atomic():
            borrowing = get_object_or_404(
                self.get_queryset().select_for_update(),
                pk=pk,
            )

            if borrowing.actual_return_date is not None:
                return Response(
                    {"error": "Borrowing has already been returned"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            borrowing.actual_return_date = timezone.now().date()
            borrowing.save(update_fields=["actual_return_date"])

            book = borrowing.book
            book.inventory += 1
            book.save(update_fields=["inventory"])

        serializer = self.get_serializer(borrowing)
        return Response(serializer.data, status=status.HTTP_200_OK)
