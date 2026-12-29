from django.db import IntegrityError, transaction
from django.test import TestCase

from apps.core.tests.factories import make_booking, make_user
from apps.trust.models import Block, Declaration, DeclarationKind, Report, Review


class TrustTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.driver = make_user(email="driver@example.com", name="Driver")
        cls.passenger = make_user(email="passenger@example.com", name="Passenger")
        cls.booking = make_booking(driver=cls.driver, passenger=cls.passenger)

    def assertRejected(self, model, **fields):
        with self.assertRaises(IntegrityError), transaction.atomic():
            model.objects.create(**fields)


class ReviewTests(TrustTestCase):
    def review(self, **extra):
        return {"booking": self.booking, "author": self.passenger, "subject": self.driver, "rating": 5, **extra}

    def test_rating_must_be_1_to_5(self):
        Review.objects.create(**self.review(rating=1))
        Review.objects.create(**self.review(author=self.driver, subject=self.passenger, rating=5))
        self.assertRejected(Review, **self.review(rating=0))
        self.assertRejected(Review, **self.review(rating=6))

    def test_one_review_per_author_per_booking_even_after_deletion(self):
        Review.objects.create(**self.review()).soft_delete()
        self.assertRejected(Review, **self.review(rating=4))

    def test_cannot_review_yourself(self):
        self.assertRejected(Review, **self.review(subject=self.passenger))


class ReportTests(TrustTestCase):
    def test_cannot_report_yourself(self):
        self.assertRejected(Report, reporter=self.passenger, subject=self.passenger,
                            category="safety", detail="x", status="open")

    def test_booking_is_optional(self):
        report = Report.objects.create(reporter=self.passenger, subject=self.driver,
                                       category="safety", detail="Drove dangerously", status="open")
        self.assertIsNone(report.booking)


class BlockTests(TrustTestCase):
    def test_cannot_block_yourself(self):
        self.assertRejected(Block, blocker=self.passenger, blocked=self.passenger)

    def test_pair_is_unique_while_live(self):
        Block.objects.create(blocker=self.passenger, blocked=self.driver)
        self.assertRejected(Block, blocker=self.passenger, blocked=self.driver)

    def test_can_block_again_after_unblocking(self):
        Block.objects.create(blocker=self.passenger, blocked=self.driver).soft_delete()
        Block.objects.create(blocker=self.passenger, blocked=self.driver)

    def test_each_direction_is_separate(self):
        Block.objects.create(blocker=self.passenger, blocked=self.driver)
        Block.objects.create(blocker=self.driver, blocked=self.passenger)


class DeclarationTests(TrustTestCase):
    def test_stores_version_and_acceptance_time(self):
        d = Declaration.objects.create(user=self.driver, kind=DeclarationKind.INSURANCE, text_version="2026-1")
        self.assertIsNotNone(d.accepted_at)
        self.assertIsNone(d.ip)
