from django.db import IntegrityError, transaction
from django.test import TestCase
from django.utils import timezone

from apps.core.tests.factories import make_user

PHONE = "+447700900123"


class VerifiedPhoneUniqueTests(TestCase):
    def test_two_verified_accounts_cannot_share_a_phone(self):
        make_user(email="a@example.com", phone=PHONE, phone_verified_at=timezone.now())
        with self.assertRaises(IntegrityError), transaction.atomic():
            make_user(email="b@example.com", phone=PHONE, phone_verified_at=timezone.now())

    def test_unverified_numbers_may_repeat(self):
        make_user(email="a@example.com", phone=PHONE, phone_verified_at=timezone.now())
        make_user(email="b@example.com", phone=PHONE)    # not verified: allowed

    def test_blank_phones_do_not_count(self):
        make_user(email="a@example.com", phone_verified_at=timezone.now())
        make_user(email="b@example.com", phone_verified_at=timezone.now())

    def test_soft_deleted_account_frees_the_number(self):
        old = make_user(email="a@example.com", phone=PHONE, phone_verified_at=timezone.now())
        old.soft_delete()
        make_user(email="b@example.com", phone=PHONE, phone_verified_at=timezone.now())

    def test_stripe_account_id_is_empty_by_default(self):
        self.assertIsNone(make_user(email="a@example.com").stripe_account_id)
