import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SECRET_KEY = os.environ["SECRET_KEY"]
DEBUG = False
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]
ROOT_URLCONF = "urls"
INSTALLED_APPS = [
    "django.contrib." + x
    for x in ["admin", "auth", "contenttypes", "sessions", "messages", "staticfiles"]
] + ["rest_framework", "learn"]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
TEMPLATES = [
    dict(
        BACKEND="django.template.backends.django.DjangoTemplates",
        APP_DIRS=True,
        OPTIONS={
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ]
        },
    )
]
STATIC_URL = "/static/"
DATABASES = {
    "default": {"ENGINE": "django.db.backends.sqlite3", "NAME": BASE_DIR / "db.sqlite3"}
}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
AUTH_USER_MODEL = "learn.User"
REST_FRAMEWORK = {"DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"]}
REST_FRAMEWORK.update(
    DEFAULT_PAGINATION_CLASS="rest_framework.pagination.LimitOffsetPagination",
    PAGE_SIZE=10,
    EXCEPTION_HANDLER="learn.api.problem",
)
INSTALLED_APPS += ["drf_spectacular", "drf_spectacular_sidecar"]
MEDIA_ROOT = BASE_DIR / "media"
REST_FRAMEWORK["DEFAULT_SCHEMA_CLASS"] = "drf_spectacular.openapi.AutoSchema"
SPECTACULAR_SETTINGS = {
    "TITLE": "Lector В· РћРЅР»Р°Р№РЅ-РЅР°РІС‡Р°РЅРЅСЏ",
    "VERSION": "1.0",
    "SWAGGER_UI_DIST": "SIDECAR",
    "SWAGGER_UI_FAVICON_HREF": "SIDECAR",
}
STATIC_ROOT = BASE_DIR / "staticfiles"
PROD = os.getenv("APP_ENV", "dev") == "prod"
ALLOWED_HOSTS = os.getenv("HOSTS", "localhost,127.0.0.1").split(",")
DATABASES["default"]["NAME"] = os.getenv("DB_PATH", str(BASE_DIR / "db.sqlite3"))
MEDIA_ROOT = Path(os.getenv("STORAGE", str(MEDIA_ROOT)))
from datetime import timedelta

INSTALLED_APPS.append("rest_framework_simplejwt.token_blacklist")
REST_FRAMEWORK.update(
    DEFAULT_AUTHENTICATION_CLASSES=["learn.authentication.SessionJWT"],
    DEFAULT_PERMISSION_CLASSES=["rest_framework.permissions.IsAuthenticated"],
)
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=5),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=1),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
    "TOKEN_REFRESH_SERIALIZER": "learn.identity.Rotate",
}
CLIENT = os.getenv("CLIENT_ORIGIN", "http://localhost:5173")
MIDDLEWARE.insert(1, "learn.cors.Cors")
SECURE_SSL_REDIRECT = SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = PROD
GITHUB_ID = os.getenv("GITHUB_ID")
GITHUB_SECRET = os.getenv("GITHUB_SECRET")
CALLBACK = os.getenv("CALLBACK", "http://127.0.0.1:8000/oauth/callback/")
DATA_UPLOAD_MAX_MEMORY_SIZE = 22 * 1024**2
MIDDLEWARE.insert(2, "learn.guard.Size")
REST_FRAMEWORK["DEFAULT_PARSER_CLASSES"] = [
    "rest_framework.parsers.JSONParser",
    "rest_framework.parsers.MultiPartParser",
    "rest_framework.parsers.FormParser",
]
