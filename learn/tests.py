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

    def test_crud(self):
        self.client.force_authenticate(self.teacher)
        for resource, data, model in [
            ("courses", {"teacher": self.teacher.pk}, Course),
            ("lessons", {"course": self.course.pk}, Lesson),
        ]:
            url = "/" + resource + "/"
            r = self.client.post(url, dict(title="Web", **data))
            print("POST", url, r.status_code)
            self.assertEqual(r.status_code, 201)
            pk = r.data["id"]
            obj = url + str(pk) + "/"
            self.assertEqual(self.client.get(obj).data["title"], "Web")
            self.assertEqual(
                self.client.put(obj, dict(title="REST", **data)).status_code, 200
            )
            self.assertEqual(self.client.patch(obj, {"title": "HTTP"}).status_code, 200)
            self.assertEqual(model.objects.get(pk=pk).title, "HTTP")
            self.assertEqual(
                self.client.get(url + "?search=HTTP&ordering=-id&limit=1").data[
                    "count"
                ],
                1,
            )
            self.assertEqual(self.client.delete(obj).status_code, 204)
            self.assertFalse(model.objects.filter(pk=pk).exists())
            print("GET 200 | PUT 200 | PATCH 200 | DELETE 204")
            self.assertEqual(self.client.get(obj).status_code, 404)
            bad = self.client.post(url, {"title": " "})
            self.assertEqual(bad.data["status"], 400)
            print("POST invalid", bad.status_code, bad.data["title"])

    def test_queries(self):
        from django.db import connection
        from django.test.utils import CaptureQueriesContext

        self.client.force_authenticate(self.teacher)
        Course.objects.bulk_create(
            [Course(teacher=self.teacher, title=str(i)) for i in range(8)]
        )
        with CaptureQueriesContext(connection) as before:
            for c in Course.objects.all():
                list(c.lessons.all())
        with CaptureQueriesContext(connection) as after:
            result = self.client.get("/courses/")
        self.assertEqual(result.data["results"][0]["lessons"][0]["title"], "Intro")
        self.assertEqual(len(after), 3)
        print(
            "9 courses | lazy SQL:",
            len(before),
            "| prefetch + pagination SQL:",
            len(after),
        )

    def test_files(self):
        import tempfile
        from django.core.files.uploadedfile import SimpleUploadedFile

        self.client.force_authenticate(self.teacher)
        url = f"/lessons/{self.lesson.pk}/"
        with tempfile.TemporaryDirectory() as d, self.settings(MEDIA_ROOT=d):
            for data, expected in [(b"fake", 400), (b"%PDF-1.7 sample", 201)]:
                r = self.client.post(
                    url + "upload/",
                    {"file": SimpleUploadedFile("lesson.pdf", data, "application/pdf")},
                )
                print("POST", url + "upload/", r.status_code)
                self.assertEqual(r.status_code, expected)
            r = self.client.get(url + "download/")
            self.assertEqual(b"".join(r.streaming_content), data)
            r.close()
            print("GET download 200 | bytes match")
        for url in ["/docs/", "/schema/"]:
            r = self.client.get(url)
            self.assertEqual(r.status_code, 200)
            print("GET", url, r.status_code, len(r.content), "bytes")

    def test_preview(self):
        from unittest.mock import patch
        from django.core.cache import cache
        from .media import fetch
        import requests

        cache.clear()
        self.client.force_authenticate(self.teacher)
        key = "abcdefghijk"
        with (
            patch("learn.media.pool.submit") as job,
            patch("learn.media.requests.get") as get,
        ):
            r = self.client.post("/preview/", {"video": key})
            self.assertEqual(r.status_code, 202)
            job.assert_called_once_with(fetch, key)
            print("POST /preview/ 202 | pending | mocked worker")
            get.return_value.json.return_value = {"title": "Python"}
            fetch(key)
            self.assertEqual(
                self.client.post("/preview/", {"video": key}).data["title"], "Python"
            )
            self.assertEqual(job.call_count, 1)
            print("oEmbed mock | cache hit | jobs:", job.call_count)
            get.side_effect = requests.Timeout()
            fetch(key)
            self.assertEqual(cache.get(key)["state"], "unavailable")
            print("timeout mock -> unavailable")

    def test_session(self):
        import secrets

        data = {"username": "newstudent", "password": secrets.token_urlsafe(24)}

        def send(path, payload, code):
            r = self.client.post(path, payload, format="json")
            print("POST", path, r.status_code)
            self.assertEqual(r.status_code, code)
            return r.data

        send("/register/", data, 201)
        user = User.objects.get(username=data["username"])
        self.assertNotEqual(user.password, data["password"])
        self.assertTrue(user.check_password(data["password"]))
        print("Password hash:", user.password.split("$")[0])
        tokens = send("/login/", data, 200)
        current = send("/refresh/", {"refresh": tokens["refresh"]}, 200)
        send("/refresh/", {"refresh": tokens["refresh"]}, 401)
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + current["access"])
        self.assertEqual(self.client.get("/courses/").status_code, 200)
        send("/logout/", {"refresh": current["refresh"]}, 201)
        self.assertEqual(self.client.get("/courses/").status_code, 401)
        print("GET /courses/ after logout 401")
        self.client.credentials()
        send("/refresh/", {"refresh": current["refresh"]}, 401)

    def test_roles(self):
        from .models import Progress, Quiz
        from django.conf import settings

        path = f"/courses/{self.course.pk}/"
        self.assertEqual(self.client.get(path).status_code, 401)
        print("Anonymous GET 401")
        for role, code in [("student", 403), ("teacher", 403), ("admin", 200)]:
            u = User.objects.create(username=role, role=role)
            self.client.force_authenticate(u)
            r = self.client.patch(path, {"title": "New"})
            print(role, "PATCH non-owned course", r.status_code)
            self.assertEqual(r.status_code, code)
        self.client.force_authenticate(self.teacher)
        self.assertEqual(self.client.patch(path, {"title": "Course"}).status_code, 200)
        print("Owner PATCH 200")
        self.client.force_authenticate(User.objects.get(username="student"))
        Quiz.objects.create(lesson=self.lesson, question="2+2?", answer="4")
        url = f"/quiz/{self.lesson.pk}/"
        self.assertEqual(self.client.get(url).status_code, 403)
        self.assertEqual(
            self.client.post(f"/enroll/{self.course.pk}/").status_code, 200
        )
        self.assertFalse(self.client.post(url, {"answer": "3"}).data["correct"])
        self.assertTrue(self.client.post(url, {"answer": "4"}).data["correct"])
        self.assertEqual(Progress.objects.count(), 1)
        print("Enrollment -> quiz -> progress: 1")
        self.assertEqual(
            self.client.options(path, HTTP_ORIGIN=settings.CLIENT).status_code, 204
        )
        self.assertNotIn(
            "Access-Control-Allow-Origin",
            self.client.get(path, HTTP_ORIGIN="https://other.example"),
        )
        print("CORS allowed 204 | foreign origin excluded")

    def test_security(self):
        from unittest.mock import patch
        import secrets
        from urllib.parse import urlparse, parse_qs
        from .models import External

        r = self.client.post(
            "/register/",
            {
                "username": "unsafe",
                "password": secrets.token_urlsafe(18),
                "role": "admin",
            },
            format="json",
        )
        self.assertEqual(r.status_code, 400)
        self.assertFalse(User.objects.filter(username="unsafe").exists())
        print("Mass assignment -> 400 | no account created")
        self.assertEqual(
            self.client.get("/health", CONTENT_LENGTH="24000000").status_code, 413
        )
        print("Oversized request -> 413")
        with (
            self.settings(GITHUB_ID="test", GITHUB_SECRET=secrets.token_hex(24)),
            patch("learn.oauth.requests.post") as post,
            patch("learn.oauth.requests.get") as get,
        ):
            post.return_value.json.return_value = {
                "access_token": secrets.token_urlsafe()
            }
            get.return_value.json.return_value = {"id": 42}
            r = self.client.get("/oauth/start/")
            query = parse_qs(urlparse(r.url).query)
            self.assertEqual(query["code_challenge_method"], ["S256"])
            print("OAuth mock | GET /oauth/start/", r.status_code, "PKCE S256")
            params = {"state": query["state"][0], "code": secrets.token_urlsafe()}
            url = "/oauth/callback/"
            r = self.client.get(url, params)
            self.assertEqual(r.status_code, 200)
            self.assertIn("refresh", r.json())
            self.assertEqual(External.objects.get().user.role, "student")
            self.assertEqual(self.client.get(url, params).status_code, 400)
            print("Callback 200 | replay 400 | new role: student")
            self.client.credentials(HTTP_AUTHORIZATION="Bearer " + r.json()["access"])
            self.assertEqual(self.client.get("/courses/").status_code, 200)
            print("Issued JWT -> GET /courses/ 200")
