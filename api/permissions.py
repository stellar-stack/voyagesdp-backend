from rest_framework.permissions import BasePermission

class IsPostOwnerOrAdmin(BasePermission):
    def has_object_permission(self, request, view, obj):
        return (
            obj.user == request.user or
            request.user.role == 'ADMIN'
        )
