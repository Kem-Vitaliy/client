from .models import Course, Lesson


def courses():
    return (
        Course.objects.select_related("teacher")
        .prefetch_related("lessons")
        .order_by("id")
    )


def lessons():
    return Lesson.objects.select_related("course").order_by("id")
