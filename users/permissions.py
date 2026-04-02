from rest_framework.permissions import BasePermission


class IsAdminUser(BasePermission):
    """Only admin role users can proceed."""
    message = "You need admin privileges to do this."

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_admin_user


class IsAnalystOrAbove(BasePermission):
    """Analyst and admin can access; viewers cannot."""
    message = "Analyst or admin role required."

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_analyst


class IsOwnerOrAdmin(BasePermission):
    """Useful for object-level checks — owner or admin can edit."""

    def has_object_permission(self, request, view, obj):
        if request.user.is_admin_user:
            return True
        # assumes obj has a `user` FK — works for transactions
        return obj.user == request.user
