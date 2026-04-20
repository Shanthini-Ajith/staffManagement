"""
Custom permissions for accounts app.
"""

from rest_framework import permissions


class IsAdmin(permissions.BasePermission):
    """
    Permission to check if user is an admin.
    """

    def has_permission(self, request, view):
        """
        Check if user is an admin.
        """
        return bool(request.user and request.user.is_authenticated and request.user.is_admin())


class IsManager(permissions.BasePermission):
    """
    Permission to check if user is a manager.
    """

    def has_permission(self, request, view):
        """
        Check if user is a manager.
        """
        return bool(request.user and request.user.is_authenticated and request.user.is_manager())


class IsManagerOrAdmin(permissions.BasePermission):
    """
    Permission to check if user is a manager or admin.
    """

    def has_permission(self, request, view):
        """
        Check if user is a manager or admin.
        """
        return bool(
            request.user and request.user.is_authenticated and (
                request.user.is_manager() or request.user.is_admin()
            )
        )


class IsOwnerOrAdmin(permissions.BasePermission):
    """
    Permission to check if user owns the object or is an admin.
    """

    def has_object_permission(self, request, view, obj):
        """
        Check if user owns the object or is an admin.
        """
        return bool(
            obj.id == request.user.id or request.user.is_admin()
        )
