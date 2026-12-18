from .guard import Strict
from .authentication import check
import uuid
from rest_framework import serializers, generics
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken, TokenError
from rest_framework_simplejwt.serializers import (
    TokenObtainPairSerializer,
    TokenRefreshSerializer,
)
from rest_framework_simplejwt.views import TokenObtainPairView
from .models import User, Revoked


class Pair(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["sid"] = str(uuid.uuid4())
        return token


class Login(TokenObtainPairView):
    serializer_class = Pair


class Rotate(TokenRefreshSerializer):
    def validate(self, attrs):
        check(RefreshToken(attrs["refresh"]))
        return super().validate(attrs)


class Signup(Strict, serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True, min_length=12, max_length=128, trim_whitespace=False
    )

    class Meta:
        model = User
        fields = ["username", "password"]

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class Register(generics.CreateAPIView):
    permission_classes = [AllowAny]
    serializer_class = Signup


class LogoutData(Strict, serializers.Serializer):
    refresh = serializers.CharField(write_only=True)

    def create(self, validated_data):
        try:
            token = RefreshToken(validated_data["refresh"])
        except TokenError:
            raise serializers.ValidationError("Некоректний токен")
        if token.get("sid") != self.context["request"].auth.get("sid"):
            raise serializers.ValidationError("Інша сесія")
        token.blacklist()
        return Revoked.objects.create(sid=token["sid"])


class Logout(generics.CreateAPIView):
    serializer_class = LogoutData
