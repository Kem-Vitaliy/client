from .guard import Strict
import requests
from django.core.cache import cache
from concurrent.futures import ThreadPoolExecutor
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema

pool = ThreadPoolExecutor(max_workers=3)


class Video(Strict, serializers.Serializer):
    video = serializers.RegexField(r"^[a-zA-Z0-9_-]{11}$")


def fetch(video):
    try:
        r = requests.get(
            "https://www.youtube.com/oembed",
            params={
                "url": "https://www.youtube.com/watch?v=" + video,
                "format": "json",
            },
            timeout=(2, 4),
        )
        r.raise_for_status()
        data = {"state": "ready", "title": r.json()["title"]}
    except (requests.RequestException, ValueError, KeyError, TypeError):
        data = {"state": "unavailable"}
    cache.set(video, data, 600 if data["state"] == "ready" else 20)


class Preview(APIView):
    @extend_schema(
        request=Video,
        responses={200: dict, 202: dict},
        description="Метадані YouTube. Повторіть POST, щоб прочитати стан.",
    )
    def post(self, request):
        data = Video(data=request.data)
        data.is_valid(raise_exception=True)
        key = data.validated_data["video"]
        if cache.add(key, {"state": "pending"}, 30):
            pool.submit(fetch, key)
            return Response({"state": "pending"}, status=202)
        result = cache.get(key, {"state": "pending"})
        return Response(result, status=202 if result["state"] == "pending" else 200)
