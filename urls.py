from django.contrib import admin
from django.urls import path
from django.http import JsonResponse
from learn.services import status

urlpatterns = [
    path("health", lambda request: JsonResponse(status())),
    path("admin/", admin.site.urls),
]
from rest_framework.routers import DefaultRouter
from learn.api import Courses, Lessons

router = DefaultRouter()
router.register("courses", Courses)
router.register("lessons", Lessons)
urlpatterns += router.urls
