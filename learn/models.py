from django.db import models as m
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    role = m.CharField(
        max_length=12,
        choices=[(x, x) for x in ["student", "teacher", "admin"]],
        default="student",
    )


class Course(m.Model):
    teacher = m.ForeignKey(User, on_delete=m.PROTECT)
    title = m.CharField(max_length=120, db_index=True)

    def __str__(self):
        return self.title


class Lesson(m.Model):
    course = m.ForeignKey(Course, on_delete=m.CASCADE, related_name="lessons")
    title = m.CharField(max_length=120)
    body = m.TextField(blank=True)

    def __str__(self):
        return self.title


class Enrollment(m.Model):
    student = m.ForeignKey(User, on_delete=m.CASCADE)
    course = m.ForeignKey(Course, on_delete=m.CASCADE)

    class Meta:
        unique_together = ("student", "course")


class Progress(m.Model):
    student = m.ForeignKey(User, on_delete=m.CASCADE)
    lesson = m.ForeignKey(Lesson, on_delete=m.CASCADE)

    class Meta:
        unique_together = ("student", "lesson")


class Quiz(m.Model):
    lesson = m.OneToOneField(Lesson, on_delete=m.CASCADE)
    question = m.TextField()
    answer = m.CharField(max_length=200)


class Material(m.Model):
    lesson = m.OneToOneField(Lesson, on_delete=m.CASCADE)
    file = m.FileField(upload_to="lessons/%Y/%m")


class Revoked(m.Model):
    sid = m.UUIDField(unique=True)


class External(m.Model):
    github_id = m.PositiveBigIntegerField(unique=True)
    user = m.OneToOneField(User, on_delete=m.CASCADE)
