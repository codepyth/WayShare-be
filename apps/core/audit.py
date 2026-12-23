# apps/core/audit.py — the one way to write an audit row.
from .models import AuditLog


def record_transition(*, actor, action, instance, before=None, after=None, ip=None):
    """Append one AuditLog row for a status change on `instance`.

    Call it from service functions, never from signals (signals miss queryset.update()).
    It opens no transaction of its own: call it inside the service's transaction.atomic()
    block, so the status change and its audit row commit or roll back together.

    actor    the User who made the change, or None for the system (e.g. the expiry job)
    action   "<entity>.<event>", e.g. "booking.accepted"
    instance the model instance that changed; entity and entity_id are taken from it
    before   / after: JSON-serialisable dicts of what changed (UUIDs and datetimes are fine)
    ip       the client's IP, or None until the real client IP is decided (§17.4 H3)
    """
    if not action:
        raise ValueError("record_transition() needs an action, e.g. 'booking.accepted'.")
    if instance.pk is None:
        raise ValueError("record_transition() needs a saved instance.")

    return AuditLog.objects.create(
        actor=actor,
        action=action,
        entity=instance._meta.model_name,
        entity_id=instance.pk,
        before=before,
        after=after,
        ip=ip,
    )
