from django.test import TestCase
from django.utils import timezone

from apps.core.models import EmailLog, EmailStatus
from apps.core.tests.factories import make_booking, make_user


class EmailLogTests(TestCase):
    def test_logs_an_email_against_a_booking(self):
        driver = make_user(email="driver@example.com")
        passenger = make_user(email="passenger@example.com")
        booking = make_booking(driver=driver, passenger=passenger)

        log = EmailLog.objects.create(
            user=passenger, booking=booking, template="booking_accepted",
            status=EmailStatus.SENT, sent_at=timezone.now(),
        )

        self.assertEqual(list(booking.email_logs.all()), [log])
        self.assertEqual(log.provider_message_id, "")

    def test_booking_is_optional(self):
        user = make_user(email="user@example.com")
        log = EmailLog.objects.create(user=user, template="password_reset", status=EmailStatus.FAILED)
        self.assertIsNone(log.booking)
