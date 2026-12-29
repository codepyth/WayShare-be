# apps/messaging/models.py — in-app messages on a booking (phase 5). Table only: in-app messaging
# is out of scope for phase 1 (rejected, §19); drivers and passengers use the phone until then.
from django.conf import settings
from django.db import models
from django.utils import timezone
from apps.core.models import BaseModel


class Message(BaseModel):
    booking = models.ForeignKey("rides.Booking", on_delete=models.PROTECT, related_name="messages")
    sender  = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="messages_sent")
    body    = models.TextField()
    sent_at = models.DateTimeField(default=timezone.now)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "messages"
        ordering = ("sent_at",)

    def __str__(self):
        return f"Message from {self.sender} on {self.booking_id}"
