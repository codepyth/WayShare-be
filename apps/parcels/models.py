# apps/parcels/models.py — parcels (phase 4). Tables only: "parcel bookings only", "photos not
# deletable during a dispute window" and the receiver-PIN release belong to the phase 4 services.
from django.conf import settings
from django.db import models
from django.db.models import Q
from apps.core.models import BaseModel


class HandoffStage(models.TextChoices):
    COLLECTION = "collection", "Collection"
    DELIVERY   = "delivery", "Delivery"


class ParcelDetail(BaseModel):
    # 1:1 with a booking where kind = parcel. size is plain text until phase 4 defines its values.
    booking                      = models.OneToOneField("rides.Booking", on_delete=models.PROTECT,
                                                        related_name="parcel_detail")
    description                  = models.TextField()
    size                         = models.CharField(max_length=30)
    declared_value_pence         = models.PositiveIntegerField()
    collection_point             = models.TextField()
    delivery_point               = models.TextField()
    prohibited_items_declared_at = models.DateTimeField()
    receiver_name                = models.CharField(max_length=120)
    receiver_phone               = models.CharField(max_length=20)    # E.164
    delivery_pin_hash            = models.CharField(max_length=128)   # never store the PIN itself

    class Meta:
        db_table    = "parcel_details"
        constraints = (
            models.CheckConstraint(condition=Q(declared_value_pence__gt=0), name="parcel_declared_value_positive"),
        )

    def __str__(self):
        return f"Parcel for {self.booking_id}"


class HandoffPhoto(BaseModel):
    booking     = models.ForeignKey("rides.Booking", on_delete=models.PROTECT, related_name="handoff_photos")
    stage       = models.CharField(max_length=10, choices=HandoffStage.choices)
    storage_key = models.CharField(max_length=255)
    taken_by    = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT,
                                    related_name="handoff_photos_taken")
    taken_at    = models.DateTimeField()

    class Meta:
        db_table = "handoff_photos"
        ordering = ("taken_at",)

    def __str__(self):
        return f"{self.stage} photo for {self.booking_id}"


class Dispute(BaseModel):
    # category and outcome are plain text until phase 4 defines their values.
    booking     = models.ForeignKey("rides.Booking", on_delete=models.PROTECT, related_name="disputes")
    raised_by   = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="disputes_raised")
    category    = models.CharField(max_length=50)
    detail      = models.TextField()
    evidence    = models.JSONField(null=True, blank=True)
    outcome     = models.CharField(max_length=50, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "disputes"
        ordering = ("-created_at",)

    def __str__(self):
        return f"{self.category} on {self.booking_id}"
