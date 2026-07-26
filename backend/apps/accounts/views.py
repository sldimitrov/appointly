"""Account API views."""

from django.contrib.auth import get_user_model
from drf_spectacular.utils import extend_schema
from rest_framework import generics, permissions
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.serializers import RegisterSerializer, UserReadSerializer

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    """Register a new business owner account."""

    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class MeView(APIView):
    """Return the authenticated user's profile."""

    @extend_schema(responses=UserReadSerializer)
    def get(self, request: Request) -> Response:
        return Response(UserReadSerializer(request.user).data)
