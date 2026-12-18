from rest_framework import serializers, viewsets, filters
from rest_framework.views import exception_handler
from .models import Course, Lesson
from .repository import courses, lessons


def problem(exc, context):
    r = exception_handler(exc, context)
    if r is not None:
        r.data = {"status": r.status_code, "title": r.status_text, "errors": r.data}
    return r


class LessonData(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ["id", "course", "title", "body"]


class CourseData(serializers.ModelSerializer):
    lessons = LessonData(many=True, read_only=True)

    class Meta:
        model = Course
        fields = ["id", "title", "teacher", "lessons"]


class Catalog(viewsets.ModelViewSet):
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["title"]
    ordering_fields = ["id", "title"]
    ordering = ["id"]


class Courses(Catalog):
    """Каталог курсів із вкладеними уроками. Пошук за назвою."""

    queryset = courses()
    serializer_class = CourseData


class Lessons(Catalog):
    """Уроки. Для створення передайте ідентифікатор курсу та назву."""

    queryset = lessons()
    serializer_class = LessonData
