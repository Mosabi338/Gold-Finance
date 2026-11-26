from django.db import transaction
from django.db.models import Q
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import SyncCursor, SyncRecord
from .serializers import PullQuerySerializer, PushSerializer, RecordSerializer

PAGE_SIZE = 500


class PushView(APIView):
    def post(self, request):
        body = PushSerializer(data=request.data)
        body.is_valid(raise_exception=True)
        changes = body.validated_data["changes"]

        with transaction.atomic():
            # The row lock keeps seq values unique when two devices push at once.
            cursor, _ = SyncCursor.objects.select_for_update().get_or_create(
                user=request.user
            )
            for change in changes:
                already_applied_or_newer = SyncRecord.objects.filter(
                    user=request.user,
                    table=change["table"],
                    record_id=change["record_id"],
                ).filter(
                    Q(change_id=change["change_id"])
                    | Q(updated_at__gt=change["updated_at"])
                )
                if already_applied_or_newer.exists():
                    continue

                cursor.last_seq += 1
                SyncRecord.objects.update_or_create(
                    user=request.user,
                    table=change["table"],
                    record_id=change["record_id"],
                    defaults={
                        "change_id": change["change_id"],
                        "data": change["data"],
                        "updated_at": change["updated_at"],
                        "deleted_at": change["deleted_at"],
                        "seq": cursor.last_seq,
                    },
                )
            cursor.save()

        # Skipped changes are acked too, otherwise the phone would retry them forever.
        acked = [str(change["change_id"]) for change in changes]
        return Response({"acked": acked, "cursor": cursor.last_seq})


class PullView(APIView):
    def get(self, request):
        query = PullQuerySerializer(data=request.query_params)
        query.is_valid(raise_exception=True)
        since = query.validated_data["since"]

        # One extra row tells us whether another page exists without a count query.
        rows = list(
            SyncRecord.objects.filter(user=request.user, seq__gt=since).order_by("seq")[
                : PAGE_SIZE + 1
            ]
        )
        has_more = len(rows) > PAGE_SIZE
        rows = rows[:PAGE_SIZE]

        return Response(
            {
                "records": RecordSerializer(rows, many=True).data,
                "cursor": rows[-1].seq if rows else since,
                "has_more": has_more,
            }
        )