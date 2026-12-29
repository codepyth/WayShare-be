from django.db import IntegrityError, transaction
from django.test import TestCase
from django.utils import timezone

from apps.core.tests.factories import make_booking, make_user
from apps.parcels.models import Dispute, HandoffPhoto, HandoffStage, ParcelDetail
from apps.rides.constants import BookingKind


class ParcelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.driver = make_user(email="driver@example.com")
        cls.sender = make_user(email="sender@example.com")
        cls.booking = make_booking(driver=cls.driver, passenger=cls.sender, kind=BookingKind.PARCEL, seats=0)

    def detail(self, **extra):
        return {"booking": self.booking, "description": "Books", "size": "small", "declared_value_pence": 5000,
                "collection_point": "Euston", "delivery_point": "Piccadilly",
                "prohibited_items_declared_at": timezone.now(), "receiver_name": "Sam",
                "receiver_phone": "+447700900123", "delivery_pin_hash": "argon2$hash", **extra}

    def test_declared_value_must_be_positive(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            ParcelDetail.objects.create(**self.detail(declared_value_pence=0))

    def test_one_parcel_detail_per_booking(self):
        ParcelDetail.objects.create(**self.detail())
        with self.assertRaises(IntegrityError), transaction.atomic():
            ParcelDetail.objects.create(**self.detail())

    def test_photos_and_disputes_attach_to_the_booking(self):
        HandoffPhoto.objects.create(booking=self.booking, stage=HandoffStage.COLLECTION, storage_key="k1",
                                    taken_by=self.driver, taken_at=timezone.now())
        Dispute.objects.create(booking=self.booking, raised_by=self.sender, category="damaged", detail="Wet")
        self.assertEqual(self.booking.handoff_photos.count(), 1)
        self.assertEqual(self.booking.disputes.get().outcome, "")
