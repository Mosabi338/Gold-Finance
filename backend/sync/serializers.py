from rest_framework import serializers

from .models import SyncRecord

TABLES = [
    "cash_days",
    "batches",
    "purchases",
    "expenses",
    "loans",
    "loan_payments",
    "app_settings",
]


class ChangeSerializer(serializers.Serializer):
    table = serializers.ChoiceField(choices=TABLES)
    record_id = serializers.UUIDField()
    change_id = serializers.UUIDField()
    updated_at = serializers.DateTimeField()
    deleted_at = serializers.DateTimeField(allow_null=True)
    data = serializers.DictField()


class PushSerializer(serializers.Serializer):
    changes = ChangeSerializer(many=True, max_length=200)


class PullQuerySerializer(serializers.Serializer):
    since = serializers.IntegerField(min_value=0, default=0)


class RecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = SyncRecord
        fields = ["table", "record_id", "data", "updated_at", "deleted_at", "seq"]