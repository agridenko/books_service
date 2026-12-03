from django.utils import timezone
from django_q.tasks import async_task

from borrowings.models import Borrowing
from library_service.telegram_bot import send_telegram_message


def send_new_borrowing_notification(borrowing_id):
    async_task(
        "borrowings.tasks._send_new_borrowing_notification",
        borrowing_id,
    )


def _send_new_borrowing_notification(borrowing_id):
    borrowing = Borrowing.objects.select_related("book", "user").get(pk=borrowing_id)

    message = (
        f"<b>New Borrowing Created!</b>\n\n"
        f"<b>User:</b> {borrowing.user.email}\n"
        f"<b>Book:</b> {borrowing.book.title} by {borrowing.book.author}\n"
        f"<b>Expected Return:</b> {borrowing.expected_return_date}"
    )

    send_telegram_message(message)


def check_overdue_borrowings():
    """
    Daily task to check for overdue borrowings.
    - Filters for borrowings where expected_return_date <= today and actual_return_date is None
    - Sends a Telegram notification for each overdue borrowing
    - If there are no overdue borrowings, sends "No borrowings overdue today!"
    """
    today = timezone.now().date()

    # Filtering out overdue loans
    overdue_borrowings = Borrowing.objects.filter(
        expected_return_date__lte=today, actual_return_date__isnull=True
    ).select_related("book", "user")

    if not overdue_borrowings.exists():
        # If there are no overdue loans
        send_telegram_message("✅ No borrowings overdue today!")
        return

    # We send notifications for every overdue loan.
    for borrowing in overdue_borrowings:
        days_overdue = (today - borrowing.expected_return_date).days
        message = (
            f"<b>Overdue Borrowing!</b>\n\n"
            f"<b>User:</b> {borrowing.user.email}\n"
            f"<b>Book:</b> {borrowing.book.title} by {borrowing.book.author}\n"
            f"<b>Expected Return:</b> {borrowing.expected_return_date}\n"
            f"<b>Days Overdue:</b> {days_overdue}\n"
            f"<b>Daily Fee:</b> ${borrowing.book.daily_fee}"
        )
        send_telegram_message(message)
