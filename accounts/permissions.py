from rest_framework import permissions


class IsAdmin(permissions.BasePermission):
    """Allow access only to users with the admin role."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == "admin"
        )


class IsAdminOrAuditor(permissions.BasePermission):
    """Allow access to admin and auditor roles."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role in ("admin", "auditor")
        )


class IsAdminOrTechnician(permissions.BasePermission):
    """Allow access to admin and technician roles."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role in ("admin", "technician")
        )
