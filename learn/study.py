from .guard import Strict
from rest_framework.decorators import api_view
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework import serializers
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from .models import Enrollment, Progress, Course, Lesson, Quiz


class Answer(Strict, serializers.Serializer):
    answer = serializers.CharField(max_length=200)


@extend_schema(request=None, responses={200: dict})
@api_view(["POST"])
def enroll(request, pk):
    if request.user.role != "student":
        raise PermissionDenied()
    _, created = Enrollment.objects.get_or_create(
        student=request.user, course=get_object_or_404(Course, pk=pk)
    )
    return Response({"enrolled": True, "new": created})


@extend_schema(request=Answer, responses={200: dict})
@api_view(["GET", "POST"])
def quiz(request, pk):
    lesson = get_object_or_404(Lesson, pk=pk)
    if not Enrollment.objects.filter(
        student=request.user, course=lesson.course
    ).exists():
        raise PermissionDenied()
    q = get_object_or_404(Quiz, lesson=lesson)
    completed = Progress.objects.filter(student=request.user, lesson=lesson).exists()
    if request.method == "GET":
        return Response({"question": q.question, "completed": completed})
    data = Answer(data=request.data)
    data.is_valid(raise_exception=True)
    correct = data.validated_data["answer"].casefold() == q.answer.strip().casefold()
    if correct:
        Progress.objects.get_or_create(student=request.user, lesson=lesson)
    return Response({"correct": correct, "completed": completed or correct})
