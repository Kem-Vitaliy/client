from django.conf import settings
from django.http import JsonResponse
from rest_framework.exceptions import ValidationError


class Size:
    def __init__(self, get_response):
        self.next = get_response

    def __call__(self, request):
        length = request.META.get("CONTENT_LENGTH") or "0"
        if (
            not length.isdigit()
            or len(length) > 10
            or int(length) > settings.DATA_UPLOAD_MAX_MEMORY_SIZE
        ):
            return JsonResponse(
                {"status": 413, "title": "Payload too large"}, status=413
            )
        return self.next(request)


class Strict:
    def to_internal_value(self, data):
        if hasattr(data, "keys") and set(data.keys()) - {
            k for k, v in self.fields.items() if not v.read_only
        }:
            raise ValidationError({"fields": ["Зайві поля."]})
        return super().to_internal_value(data)


def failure(request, *args, **kwargs):
    return JsonResponse({"status": 500, "title": "Internal error"}, status=500)
