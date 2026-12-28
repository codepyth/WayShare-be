# apps/payments/models.py — Stripe payments (phase 3). Table only; nothing writes to it yet.
from django.db import models
from django.db.models import F, Q
from apps.core.models import BaseModel


class Payment(BaseModel):
    # One payment per booking. The link lives here only (no bookings.payment_id), so there is
    # no circular foreign key. status is plain text until phase 3 defines its values.
    booking               = models.OneToOneField("rides.Booking", on_delete=models.PROTECT, related_name="payment")
    stripe_payment_intent = models.CharField(max_length=255, unique=True)
    amount_pence          = models.PositiveIntegerField()
    commission_pence      = models.PositiveIntegerField()
    status                = models.CharField(max_length=30)
    held_at               = models.DateTimeField(null=True, blank=True)
    released_at           = models.DateTimeField(null=True, blank=True)
    refunded_at           = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table    = "payments"
        ordering    = ("-created_at",)
        constraints = (
            models.CheckConstraint(condition=Q(commission_pence__lte=F("amount_pence")),
                                   name="payment_commission_within_amount"),
        )

    def __str__(self):
        return f"{self.stripe_payment_intent} ({self.status})"
