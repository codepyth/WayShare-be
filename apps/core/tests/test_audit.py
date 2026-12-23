import uuid

from django.contrib.auth import get_user_model
from django.db import transaction
from django.test import TestCase
from django.utils import timezone

from apps.core.audit import record_transition
from apps.core.models import AuditLog


class RecordTransitionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            email="driver@example.com", name="Test Driver", password="a-long-test-password",
        )

    def test_creates_row_with_entity_taken_from_instance(self):
        log = record_transition(
            actor=self.user, action="user.updated", instance=self.user,
            before={"name": "Old"}, after={"name": "New"}, ip="203.0.113.7",
        )
        log.refresh_from_db()
        self.assertEqual(log.entity, "user")
        self.assertEqual(log.entity_id, self.user.pk)
        self.assertEqual(log.actor, self.user)
        self.assertEqual(log.action, "user.updated")
        self.assertEqual(log.before, {"name": "Old"})
        self.assertEqual(log.after, {"name": "New"})
        self.assertEqual(log.ip, "203.0.113.7")
        self.assertIsNotNone(log.at)

    def test_system_actor_is_allowed(self):
        log = record_transition(actor=None, action="user.expired", instance=self.user)
        self.assertIsNone(log.actor)
        self.assertIsNone(log.ip)

    def test_uuid_and_datetime_survive_json(self):
        ref, when = uuid.uuid4(), timezone.now()
        log = record_transition(
            actor=self.user, action="user.updated", instance=self.user,
            after={"ref": ref, "when": when},
        )
        log.refresh_from_db()
        self.assertEqual(log.after["ref"], str(ref))
        self.assertTrue(log.after["when"].startswith(when.strftime("%Y-%m-%dT%H:%M:%S")))

    def test_requires_action(self):
        with self.assertRaises(ValueError):
            record_transition(actor=self.user, action="", instance=self.user)

    def test_requires_saved_instance(self):
        unsaved = get_user_model()(email="new@example.com", name="New")
        unsaved.id = None
        with self.assertRaises(ValueError):
            record_transition(actor=None, action="user.created", instance=unsaved)

    def test_rolls_back_with_the_surrounding_transaction(self):
        with self.assertRaises(RuntimeError):
            with transaction.atomic():
                record_transition(actor=self.user, action="user.updated", instance=self.user)
                raise RuntimeError("the status change failed")
        self.assertFalse(AuditLog.objects.exists())


class AppendOnlyTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model().objects.create_user(
            email="passenger@example.com", name="Test Passenger", password="a-long-test-password",
        )
        cls.log = record_transition(actor=user, action="user.updated", instance=user)

    def test_saving_an_existing_row_is_refused(self):
        log = AuditLog.objects.get(pk=self.log.pk)
        log.action = "user.rewritten"
        with self.assertRaises(TypeError):
            log.save()

    def test_deleting_a_row_is_refused(self):
        with self.assertRaises(TypeError):
            AuditLog.objects.get(pk=self.log.pk).delete()

    def test_bulk_update_and_delete_are_refused(self):
        with self.assertRaises(TypeError):
            AuditLog.objects.filter(pk=self.log.pk).update(action="user.rewritten")
        with self.assertRaises(TypeError):
            AuditLog.objects.all().delete()
        self.assertEqual(AuditLog.objects.get(pk=self.log.pk).action, "user.updated")
