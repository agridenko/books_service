from django.utils import timezone
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Borrowing
from .serializers import BorrowingListSerializer, BorrowingDetailSerializer, BorrowingCreateSerializer
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter
from library_service.telegram_bot import send_telegram_message


class BorrowingViewSet(viewsets.ModelViewSet):
    """
    ViewSet for viewing a list of loans and loan details.
    - Accessible only to authorized users
    - Non-admin users can see only their own loans
    - Admin users can see all loans
    """
    queryset = Borrowing.objects.all()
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
        queryset = Borrowing.objects.all()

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

        # telegram message
        message = (
            f"<b>New Borrowing Created!</b>\n\n"
            f"<b>User:</b> {borrowing.user.email}\n"
            f"<b>Book:</b> {borrowing.book.title} by {borrowing.book.author}\n"
            f"<b>Expected Return:</b> {borrowing.expected_return_date}"
        )

        # send telegram message
        send_telegram_message(message)

    @action(detail=True, methods=["post"], url_path="return")
    def return_borrowing(self, request, pk=None):
        borrowing = self.get_object()

        if borrowing.actual_return_date is not None:
            return Response(
                {"error": "Borrowing has already been returned"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        borrowing.actual_return_date = timezone.now().date()
        borrowing.save()

        book = borrowing.book
        book.inventory += 1
        book.save()

        serializer = self.get_serializer(borrowing)
        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )
