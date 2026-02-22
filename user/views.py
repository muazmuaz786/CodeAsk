from django.shortcuts import render
from django.conf import settings
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.decorators import action

from django.core.cache import cache

from user.models import User
from .permissions import IsAdmin
from .serializers import LoginSerializer, UserSerializer


def set_jwt_cookies(response, access_token: str, refresh_token: str) -> None:
    """Attach JWT tokens to HttpOnly cookies (secure in production)."""
    access_max_age = int(settings.SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"].total_seconds())
    refresh_max_age = int(settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"].total_seconds())
    secure_cookie = not settings.DEBUG  # allow http locally, enforce https in prod
    samesite = "None" if secure_cookie else "Lax"

    response.set_cookie(
        "access",
        access_token,
        max_age=access_max_age,
        httponly=True,
        secure=secure_cookie,
        samesite=samesite,
        path="/",
    )
    response.set_cookie(
        "refresh",
        refresh_token,
        max_age=refresh_max_age,
        httponly=True,
        secure=secure_cookie,
        samesite=samesite,
        path="/",
    )

class UserViewSet(ModelViewSet):
    serializer_class = UserSerializer
    queryset = User.objects.all()

    def get_permissions(self):
        if self.action in ["create", "Login", "refresh", "retrieve"]:
            permission_classes = [AllowAny]
        else:
            permission_classes = [IsAuthenticated]

        return [permission() for permission in permission_classes]
    
    def get_serializer_class(self):
        if self.action == "Login":
            return LoginSerializer
        return UserSerializer
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        refresh = RefreshToken.for_user(user)
        access = str(refresh.access_token)

        response = Response(
            {
                "access": access,
                "refresh": str(refresh),
                "user": UserSerializer(user).data,
            },
            status=status.HTTP_201_CREATED,
        )
        set_jwt_cookies(response, access, str(refresh))
        return response

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        cache_key = f"user_{instance.id}"

        cached = cache.get(cache_key)
        if cached:
            return Response(cached, status=status.HTTP_200_OK)

        serializer = self.get_serializer(instance)

        cache.set(cache_key, serializer.data, timeout=36000)

        return Response(serializer.data)

    @action(detail=False, methods=["POST"], permission_classes=[AllowAny])
    def login(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data["user"]

        refresh = RefreshToken.for_user(user)

        access = str(refresh.access_token)
        response = Response(
            {
                "access": access,
                "refresh": str(refresh),
                "user": UserSerializer(user).data,
            },
            status=status.HTTP_200_OK,
        )
        set_jwt_cookies(response, access, str(refresh))
        return response

    @action(detail=False, methods=["POST"], permission_classes=[AllowAny])
    def refresh(self, request):
        """Issue a new access token (and refresh) using the refresh cookie."""
        refresh_token = (
            request.COOKIES.get("refresh")
            or request.data.get("refresh")
            or request.data.get("refresh_token")
        )

        if not refresh_token:
            return Response(
                {"detail": "Refresh token missing"},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        try:
            token = RefreshToken(refresh_token)
            access_token = str(token.access_token)
            new_refresh_token = str(token)
        except Exception:
            return Response(
                {"detail": "Invalid or expired refresh token"},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        response = Response(
            {"access": access_token, "refresh": new_refresh_token},
            status=status.HTTP_200_OK,
        )
        set_jwt_cookies(response, access_token, new_refresh_token)
        return response
