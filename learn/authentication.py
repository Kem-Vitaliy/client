from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import AuthenticationFailed
from .models import Revoked


def check(token):
    if not token.get("sid") or Revoked.objects.filter(sid=token["sid"]).exists():
        raise AuthenticationFailed("Сесію закрито")


class SessionJWT(JWTAuthentication):
    def get_user(self, validated_token):
        check(validated_token)
        return super().get_user(validated_token)
