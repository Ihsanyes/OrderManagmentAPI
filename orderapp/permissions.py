from rest_framework.permissions import BasePermission, SAFE_METHODS

class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated 
            and getattr(request.user, "role", "") == "ADMIN"
        )


class ReadOnlyOrAdmin(BasePermission):
    """Allow read for authenticated users; write only for Admins."""
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return bool(request.user and request.user.is_authenticated)
        return bool(
            request.user and request.user.is_authenticated 
            and getattr(request.user, "role", None) == "ADMIN"
        )
