from rest_framework.permissions import BasePermission


class IsCommunityAdmin(BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.created_by == request.user


class IsCommunityAdminOrModerator(BasePermission):
    def has_object_permission(self, request, view, obj):
        if obj.created_by == request.user:
            return True

        return obj.moderators.filter(user=request.user).exists()
