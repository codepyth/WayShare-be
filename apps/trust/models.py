# apps/trust/models.py — trust and safety (phase 2). Tables only: the rules that decide who may
# review, report or block arrive with the phase 2 services.
from django.conf import settings
from django.db import models
from django.db.models import F, Q
from django.utils import timezone
from apps.core.models import BaseModel

ALIVE = Q(deleted_at__isnull=True)


class DeclarationKind(models.TextChoices):
    INSURANCE        = "insurance", "Insurance"
    MOT              = "mot", "MOT"
    LICENCE          = "licence", "Licence"
    PROHIBITED_ITEMS = "prohibited_items", "Prohibited items"


class Review(BaseModel):
    # One per person per booking, only after completion (the completion rule lives in a service).
    booking      = models.ForeignKey("rides.Booking", on_delete=models.PROTECT, related_name="reviews")
    author       = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="reviews_written")
    subject      = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="reviews_received")
    rating       = models.PositiveSmallIntegerField()
    comment      = models.TextField(blank=True)
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table    = "reviews"
        ordering    = ("-created_at",)
        constraints = (
            # Counts deleted rows too: a removed review can't be replaced by a second one.
            models.UniqueConstraint(fields=("booking", "author"), name="one_review_per_author_per_booking"),
            models.CheckConstraint(condition=Q(rating__gte=1, rating__lte=5), name="review_rating_range"),
            models.CheckConstraint(condition=~Q(author=F("subject")), name="review_not_self"),
        )

    def __str__(self):
        return f"{self.rating}/5 by {self.author} for {self.subject}"


class Report(BaseModel):
    # category and status are plain text until phase 2 defines their values.
    reporter    = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="reports_made")
    subject     = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="reports_received")
    booking     = models.ForeignKey("rides.Booking", on_delete=models.PROTECT, null=True, blank=True,
                                    related_name="reports")
    category    = models.CharField(max_length=50)
    detail      = models.TextField()
    status      = models.CharField(max_length=30)
    resolved_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True,
                                    related_name="+")
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table    = "reports"
        ordering    = ("-created_at",)
        constraints = (
            models.CheckConstraint(condition=~Q(reporter=F("subject")), name="report_not_self"),
        )

    def __str__(self):
        return f"{self.category}: {self.reporter} about {self.subject}"


class Block(BaseModel):
    # Unblocking is a soft delete, so the pair is unique among live rows only and can be blocked again.
    blocker = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="blocks_made")
    blocked = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="blocks_received")

    class Meta:
        db_table    = "blocks"
        ordering    = ("-created_at",)
        constraints = (
            models.UniqueConstraint(fields=("blocker", "blocked"), condition=ALIVE, name="unique_block_pair"),
            models.CheckConstraint(condition=~Q(blocker=F("blocked")), name="block_not_self"),
        )

    def __str__(self):
        return f"{self.blocker} blocked {self.blocked}"


class Declaration(BaseModel):
    # Stores the version of the text agreed to, not a boolean.
    user         = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="declarations")
    kind         = models.CharField(max_length=20, choices=DeclarationKind.choices)
    text_version = models.CharField(max_length=20)
    accepted_at  = models.DateTimeField(default=timezone.now)
    ip           = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        db_table = "declarations"
        ordering = ("-accepted_at",)

    def __str__(self):
        return f"{self.user}: {self.kind} v{self.text_version}"
