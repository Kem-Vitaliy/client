from rest_framework.permissions import BasePermission, SAFE_METHODS
from rest_framework.exceptions import PermissionDenied
from .models import Course


def admin(user):
    return user.is_superuser or user.role == "admin"


class Ownership(BasePermission):
    def has_permission(self, request, view):
        u = request.user
        return u.is_authenticated and (
            request.method in SAFE_METHODS or admin(u) or u.role == "teacher"
        )

    def has_object_permission(self, request, view, obj):
        course = obj if isinstance(obj, Course) else obj.course
        return (
            request.method in SAFE_METHODS
            or admin(request.user)
            or course.teacher_id == request.user.pk
        )


def save_owned(view, serializer):
    u = view.request.user
    if admin(u):
        return serializer.save()
    if serializer.Meta.model is Course:
        return serializer.save(teacher=u)
    target = serializer.validated_data.get("course")
    if target and target.teacher_id != u.pk:
        raise PermissionDenied()
    return serializer.save()
