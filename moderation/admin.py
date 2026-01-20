# moderation/admin.py
from django.contrib import admin
from .models import Moderator, Report, Notification


@admin.register(Moderator)
class ModeratorAdmin(admin.ModelAdmin): 
    list_display = ('user',)
    filter_horizontal = ('communities',)

@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ('id', 'post', 'reported_by', 'reported_user', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('post__caption', 'reported_by__username', 'reported_user__username', 'reason')


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'notif_type', 'post', 'is_read', 'created_at')
    list_filter = ('notif_type', 'is_read')
    search_fields = ('message', 'user__username')