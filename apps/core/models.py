# apps/core/models.py — shared models used by every app.
import uuid
from django.conf import settings
from django.core.serializers.json import DjangoJSONEncoder
from django.db import IntegrityError, models, transaction
from django.utils import timezone

REFERENCE_RETRIES = 5


class SoftDeleteQuerySet(models.QuerySet):
    def alive(self):
        return self.filter(deleted_at__isnull=True)

    def deleted(self):
        return self.filter(deleted_at__isnull=False)

    def soft_delete(self):
        now = timezone.now()
        return self.update(deleted_at=now, updated_at=now)

    def restore(self):
        return self.update(deleted_at=None, updated_at=timezone.now())


class SoftDeleteManager(models.Manager.from_queryset(SoftDeleteQuerySet)):
    # Default manager: soft-deleted rows are hidden from every normal query.
    def get_queryset(self):
        return super().get_queryset().alive()


class BaseModel(models.Model):
    id         = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    objects     = SoftDeleteManager()             # live rows only
    all_objects = SoftDeleteQuerySet.as_manager()  # every row, for admin, audits and restores

    class Meta:
        abstract = True

    @property
    def is_deleted(self):
        return self.deleted_at is not None

    # .delete() stays a real delete on purpose (GDPR erasure, test clean-up).
    # Normal app code removes rows with soft_delete().
    def soft_delete(self):
        self.deleted_at = timezone.now()
        self.save(update_fields=("deleted_at", "updated_at"))

    def restore(self):
        self.deleted_at = None
        self.save(update_fields=("deleted_at", "updated_at"))


class UniqueReferenceMixin:
    # For models with a random `reference` (WS-/BK-). If a new row's code clashes with an
    # existing one, draw a fresh code and try again instead of failing the request.
    def save(self, *args, **kwargs):
        if not self._state.adding:
            return super().save(*args, **kwargs)
        generate = self._meta.get_field("reference").default
        for attempt in range(REFERENCE_RETRIES):
            try:
                with transaction.atomic():     # savepoint: a failed insert can't break the outer transaction
                    return super().save(*args, **kwargs)
            except IntegrityError:
                clash = type(self).all_objects.filter(reference=self.reference).exists()
                if not clash or attempt == REFERENCE_RETRIES - 1:
                    raise                      # a different rule failed, or we are out of retries
                self.reference = generate()


class AuditLogQuerySet(models.QuerySet):
    # Append-only: bulk changes would rewrite history, so they are refused outright.
    def update(self, **kwargs):
        raise TypeError("Audit log rows cannot be updated.")

    def delete(self):
        raise TypeError("Audit log rows cannot be deleted.")


class AuditLog(models.Model):
    # Append-only history of every status change (D16). Deliberately not a BaseModel:
    # no updated_at, no deleted_at, never edited. Write rows only through record_transition().
    id        = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    actor     = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True, blank=True,            # null = the system (e.g. the request-expiry job)
        on_delete=models.PROTECT,
        related_name="audit_logs",
    )
    action    = models.CharField(max_length=100)    # e.g. "booking.accepted"
    entity    = models.CharField(max_length=50)     # e.g. "booking"
    entity_id = models.UUIDField()
    before    = models.JSONField(null=True, blank=True, encoder=DjangoJSONEncoder)
    after     = models.JSONField(null=True, blank=True, encoder=DjangoJSONEncoder)
    ip        = models.GenericIPAddressField(null=True, blank=True)
    at        = models.DateTimeField(default=timezone.now)

    objects = AuditLogQuerySet.as_manager()

    class Meta:
        db_table = "audit_logs"
        ordering = ("-at",)
        indexes = [
            models.Index(fields=("entity", "entity_id"), name="audit_entity_idx"),
        ]

    def __str__(self):
        return f"{self.action} {self.entity}:{self.entity_id} at {self.at:%Y-%m-%d %H:%M:%S}"

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise TypeError("Audit log rows cannot be updated.")
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise TypeError("Audit log rows cannot be deleted.")


class EmailStatus(models.TextChoices):
    SENT   = "sent", "Sent"
    FAILED = "failed", "Failed"


class EmailLog(BaseModel):
    # Phase 1. One row per transactional email, against its booking where there is one.
    user                = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="email_logs")
    booking             = models.ForeignKey("rides.Booking", on_delete=models.PROTECT, null=True, blank=True,
                                            related_name="email_logs")
    template            = models.CharField(max_length=100)    # e.g. "booking_accepted"
    status              = models.CharField(max_length=10, choices=EmailStatus.choices)
    provider_message_id = models.CharField(max_length=255, blank=True)
    sent_at             = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "email_logs"
        ordering = ("-created_at",)

    def __str__(self):
        return f"{self.template} to {self.user} ({self.status})"
