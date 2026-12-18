from rest_framework.test import APITestCase
from .models import User, Course, Lesson, Quiz


class WebInterfaceTests(APITestCase):
    def setUp(self):
        self.teacher = User.objects.create_user(username="teacher", role="teacher")
        self.student = User.objects.create_user(username="student")
        self.admin = User.objects.create_user(username="manager", role="admin")
        self.course = Course.objects.create(teacher=self.teacher, title="Example")
        self.lesson = Lesson.objects.create(course=self.course, title="Lesson")

    def test_home_and_profile(self):
        self.assertContains(self.client.get("/"), "Lector")
        self.assertEqual(self.client.get("/me/").status_code, 401)
        self.client.force_authenticate(self.student)
        self.assertEqual(self.client.get("/me/").data["role"], "student")
        self.assertEqual(self.client.get("/people/").status_code, 403)
        self.client.post(f"/enroll/{self.course.pk}/", {}, format="json")
        self.assertEqual(self.client.get("/me/").data["enrollments"], [self.course.pk])

    def test_quiz_owner_and_role_management(self):
        url = f"/manage-quiz/{self.lesson.pk}/"
        self.client.force_authenticate(self.student)
        self.assertEqual(self.client.get(url).status_code, 403)
        self.client.force_authenticate(self.teacher)
        payload = {"question": "Two plus two?", "answer": "4"}
        self.assertEqual(self.client.put(url, payload, format="json").status_code, 200)
        self.assertEqual(Quiz.objects.get(lesson=self.lesson).answer, "4")
        self.client.force_authenticate(self.admin)
        self.assertEqual(
            self.client.patch(
                "/people/", {"id": self.student.pk, "role": "teacher"}, format="json"
            ).status_code,
            200,
        )
        self.student.refresh_from_db()
        self.assertEqual(self.student.role, "teacher")
