from rest_framework import permissions


class IsAdminOrReadOnly(permissions.BasePermission):
    """Только администраторы могут изменять объекты,
    остальные имеют доступ только для чтения"""
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user and request.user.is_staff