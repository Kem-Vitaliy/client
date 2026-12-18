from django.http import HttpResponse
from django.conf import settings
from django.utils.cache import patch_vary_headers


class Cors:
    def __init__(self, get_response):
        self.next = get_response

    def __call__(self, request):
        allowed = request.headers.get(
            "Origin"
        ) == settings.CLIENT and not request.path.startswith("/admin")
        r = (
            HttpResponse(status=204)
            if allowed and request.method == "OPTIONS"
            else self.next(request)
        )
        patch_vary_headers(r, ["Origin"])
        if allowed:
            r["Access-Control-Allow-Origin"] = settings.CLIENT
            r["Access-Control-Allow-Headers"] = "Authorization, Content-Type"
            r["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, PATCH, OPTIONS"
        return r
