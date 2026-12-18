from rest_framework.test import APITestCase
from .models import User, Course, Lesson


class Platform(APITestCase):
    def setUp(self):
        self.teacher = User.objects.create(username="mentor", role="teacher")
        self.course = Course.objects.create(teacher=self.teacher, title="Python")
        self.lesson = Lesson.objects.create(course=self.course, title="Intro")

    def test_health(self):
        r = self.client.get("/health")
        self.assertEqual(r.json(), {"status": "ok", "courses": 1})
        print("GET /health", r.status_code, r.json())
