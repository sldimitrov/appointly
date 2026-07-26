"""Shared API permissions."""

from rest_framework.permissions import BasePermission
from rest_framework.request import Request
from rest_framework.views import APIView


class HasBusiness(BasePermission):
    """Allow access only to authenticated owners who have created a business."""

    message = "You must create a business before using this endpoint."

    def has_permission(self, request: Request, view: APIView) -> bool:
        return bool(
            request.user
            and request.user.is_authenticated
            and hasattr(request.user, "business")
        )
