from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.conf import settings
from rest_framework.decorators import api_view
from drf_spectacular.utils import extend_schema
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied
from rest_framework import serializers
from django.shortcuts import get_object_or_404
from .models import Enrollment, Lesson, Progress, Quiz, User
from .roles import admin
from .guard import Strict


@never_cache
def home(request):
    return render(
        request,
        "learn/home.html",
        {"oauth_enabled": bool(settings.GITHUB_ID and settings.GITHUB_SECRET)},
    )


@api_view(["GET"])
def me(request):
    user = request.user
    return Response(
        {
            "id": user.pk,
            "username": user.username,
            "role": "admin" if admin(user) else user.role,
            "enrollments": list(
                Enrollment.objects.filter(student=user).values_list(
                    "course_id", flat=True
                )
            ),
            "completed": list(
                Progress.objects.filter(student=user).values_list(
                    "lesson_id", flat=True
                )
            ),
        }
    )


@extend_schema(request=dict, responses={200: list})
@api_view(["GET", "PATCH"])
def people(request):
    if not admin(request.user):
        raise PermissionDenied()
    if request.method == "PATCH":
        data = RoleChange(data=request.data)
        data.is_valid(raise_exception=True)
        user = get_object_or_404(User, pk=data.validated_data["id"])
        if user.is_superuser or user.pk == request.user.pk:
            raise PermissionDenied()
        user.role = data.validated_data["role"]
        user.save(update_fields=["role"])
    return Response(
        list(
            User.objects.order_by("username").values(
                "id", "username", "role", "is_superuser"
            )
        )
    )


class RoleChange(Strict, serializers.Serializer):
    id = serializers.IntegerField(min_value=1)
    role = serializers.ChoiceField(choices=["student", "teacher", "admin"])


class QuizData(Strict, serializers.ModelSerializer):
    class Meta:
        model = Quiz
        fields = ["question", "answer"]


@extend_schema(request=QuizData, responses={200: QuizData})
@api_view(["GET", "PUT", "DELETE"])
def edit_quiz(request, pk):
    lesson = get_object_or_404(Lesson.objects.select_related("course"), pk=pk)
    if not (
        admin(request.user)
        or (
            request.user.role == "teacher"
            and lesson.course.teacher_id == request.user.pk
        )
    ):
        raise PermissionDenied()
    quiz = Quiz.objects.filter(lesson=lesson).first()
    if request.method == "DELETE":
        if quiz:
            quiz.delete()
        return Response(status=204)
    if request.method == "PUT":
        data = QuizData(data=request.data)
        data.is_valid(raise_exception=True)
        quiz, _ = Quiz.objects.update_or_create(
            lesson=lesson, defaults=data.validated_data
        )
    return Response(QuizData(quiz).data if quiz else None)
