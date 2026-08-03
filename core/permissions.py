from rest_framework import permissions

class IsAdminOrReadOnly(permissions.BasePermission):
    """Sab view kar sakte hain. Sirf admin (is_staff) write kar sakta hai."""
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_authenticated and request.user.is_staff)


class IsOwnerOrAdmin(permissions.BasePermission):
    """Admin har order access kar sakta hai. Normal user sirf apna order."""
    def has_object_permission(self, request, view, obj):
        if request.user.is_staff:
            return True
        return obj.user_id == request.user.id