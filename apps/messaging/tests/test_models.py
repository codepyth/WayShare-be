from datetime import timedelta

from django.test import TestCase
from django.utils import timezone

from apps.core.tests.factories import make_booking, make_user
from apps.messaging.models import Message


class MessageTests(TestCase):
    def test_messages_read_back_oldest_first(self):
        driver = make_user(email="driver@example.com")
        passenger = make_user(email="passenger@example.com")
        booking = make_booking(driver=driver, passenger=passenger)
        now = timezone.now()
        later = Message.objects.create(booking=booking, sender=driver, body="See you at 8", sent_at=now)
        first = Message.objects.create(booking=booking, sender=passenger, body="Hi", sent_at=now - timedelta(minutes=5))

        self.assertEqual(list(booking.messages.all()), [first, later])
        self.assertIsNone(first.read_at)
