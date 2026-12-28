from django.db import IntegrityError, transaction
from django.test import TestCase

from apps.core.tests.factories import make_booking, make_user
from apps.payments.models import Payment


class PaymentTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.booking = make_booking(driver=make_user(email="driver@example.com"),
                                   passenger=make_user(email="passenger@example.com"))

    def payment(self, **extra):
        return {"booking": self.booking, "stripe_payment_intent": "pi_1", "amount_pence": 1400,
                "commission_pence": 140, "status": "held", **extra}

    def test_commission_may_equal_but_not_exceed_amount(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Payment.objects.create(**self.payment(commission_pence=1401))
        Payment.objects.create(**self.payment(commission_pence=1400))

    def test_one_payment_per_booking(self):
        Payment.objects.create(**self.payment())
        with self.assertRaises(IntegrityError), transaction.atomic():
            Payment.objects.create(**self.payment(stripe_payment_intent="pi_2"))
        # Read from the database: the failed create still set booking.payment in memory.
        self.assertEqual(Payment.objects.get(booking=self.booking).stripe_payment_intent, "pi_1")
