from django.contrib import admin
from django.urls import path
from django.http import JsonResponse
from learn.services import status

urlpatterns = [
    path("health", lambda request: JsonResponse(status())),
    path("admin/", admin.site.urls),
]
from rest_framework.routers import DefaultRouter
from learn.api import Courses, Materials

router = DefaultRouter()
router.register("courses", Courses)
router.register("lessons", Materials)
urlpatterns += router.urls
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns += [
    path("schema/", SpectacularAPIView.as_view(), name="schema"),
    path("docs/", SpectacularSwaggerView.as_view(url_name="schema")),
]
from learn.media import Preview

urlpatterns.append(path("preview/", Preview.as_view()))
from learn.identity import Login, Logout, Register
from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns += [
    path("register/", Register.as_view()),
    path("login/", Login.as_view()),
    path("refresh/", TokenRefreshView.as_view()),
    path("logout/", Logout.as_view()),
]
from learn.study import enroll, quiz

urlpatterns += [path("enroll/<int:pk>/", enroll), path("quiz/<int:pk>/", quiz)]
from learn import oauth

urlpatterns += [
    path("oauth/start/", oauth.start),
    path("oauth/callback/", oauth.callback),
]
handler500 = "learn.guard.failure"
from learn import web

urlpatterns.insert(0, path("", web.home, name="home"))
urlpatterns += [
    path("me/", web.me),
    path("people/", web.people),
    path("manage-quiz/<int:pk>/", web.edit_quiz),
]
