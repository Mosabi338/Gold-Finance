from django.conf import settings
from django.db import models


# A per-user counter that gives every accepted change a gapless seq, so the phone
# can resume from its last seq without trusting device clocks.
class SyncCursor(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, primary_key=True
    )
    last_seq = models.BigIntegerField(default=0)


class SyncRecord(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    table = models.CharField(max_length=32)
    record_id = models.UUIDField()
    change_id = models.UUIDField()
    data = models.JSONField()
    updated_at = models.DateTimeField()
    deleted_at = models.DateTimeField(null=True)
    seq = models.BigIntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "table", "record_id"], name="one_row_per_record"
            )
        ]
        indexes = [models.Index(fields=["user", "seq"])]