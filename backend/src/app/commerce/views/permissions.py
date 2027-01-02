from rest_framework.permissions import SAFE_METHODS, BasePermission
from rest_framework.request import Request
from rest_framework.views import APIView


class IsStaffOrReadOnly(BasePermission):
    def has_permission(self, request: Request, view: APIView) -> bool:  # noqa: ARG002  # pyright: ignore[reportIncompatibleMethodOverride]
        return request.method in SAFE_METHODS or request.user.is_staff
