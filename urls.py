from django.contrib import admin
from django.urls import path
from django.http import JsonResponse
from learn.services import status

urlpatterns = [
    path("health", lambda request: JsonResponse(status())),
    path("admin/", admin.site.urls),
]
