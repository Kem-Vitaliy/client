from .guard import Strict
from rest_framework import serializers, viewsets, filters
from rest_framework.views import exception_handler
from .models import Course, Lesson
from .repository import courses, lessons


def problem(exc, context):
    r = exception_handler(exc, context)
    if r is not None:
        r.data = {"status": r.status_code, "title": r.status_text, "errors": r.data}
    return r


class LessonData(Strict, serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ["id", "course", "title", "body"]


class CourseData(Strict, serializers.ModelSerializer):
    lessons = LessonData(many=True, read_only=True)

    class Meta:
        model = Course
        fields = ["id", "title", "teacher", "lessons"]


from .roles import Ownership, save_owned


class Catalog(viewsets.ModelViewSet):
    permission_classes = [Ownership]

    def perform_create(self, serializer):
        save_owned(self, serializer)

    def perform_update(self, serializer):
        save_owned(self, serializer)

    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["title"]
    ordering_fields = ["id", "title"]
    ordering = ["id"]


class Courses(Catalog):
    """Каталог курсів із вкладеними уроками. Пошук за назвою."""

    queryset = courses()
    serializer_class = CourseData

    def get_queryset(self):
        qs = super().get_queryset()
        title = self.request.query_params.get("exact")
        return qs.filter(title=title) if title else qs


class Lessons(Catalog):
    """Уроки. Для створення передайте ідентифікатор курсу та назву."""

    queryset = lessons()
    serializer_class = LessonData


from .models import Material
from django.http import FileResponse
from django.shortcuts import get_object_or_404
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response
from rest_framework.decorators import action
from drf_spectacular.utils import extend_schema
from pathlib import Path


class Upload(Strict, serializers.Serializer):
    file = serializers.FileField()

    def validate_file(self, value):
        header = value.read(12)
        value.seek(0)
        ext = Path(value.name).suffix.lower()
        if value.size > 20 * 1024**2 or not (
            (
                ext == ".pdf"
                and value.content_type == "application/pdf"
                and header.startswith(b"%PDF-")
            )
            or (
                ext == ".mp4"
                and value.content_type == "video/mp4"
                and header[4:8] == b"ftyp"
            )
        ):
            raise serializers.ValidationError("Потрібен PDF або MP4 до 20 МіБ.")
        return value


class Materials(Lessons):
    """Уроки курсу та завантаження файлів PDF / MP4."""

    @extend_schema(
        request=Upload,
        responses={201: None},
        description="Додати або замінити матеріал уроку",
    )
    @action(detail=True, methods=["post"], parser_classes=[MultiPartParser])
    def upload(self, request, pk=None):
        lesson = self.get_object()
        data = Upload(data=request.data)
        data.is_valid(raise_exception=True)
        Material.objects.update_or_create(lesson=lesson, defaults=data.validated_data)
        return Response(status=201)

    @extend_schema(
        responses={(200, "application/octet-stream"): bytes},
        description="Отримати файл як вкладення",
    )
    @action(detail=True)
    def download(self, request, pk=None):
        return FileResponse(
            get_object_or_404(Material, lesson=self.get_object()).file.open("rb"),
            as_attachment=True,
        )
