# moderation/urls.py
from django.urls import path
from .views import (
    create_report,
    delete_post,
    list_reports,
    resolve_report,
    get_notifications,
    mark_notification_read,
    suspend_user,
)

urlpatterns = [
    path('reports/create/', create_report),
    path('reports/', list_reports),
    path('reports/<int:report_id>/resolve/', resolve_report),

    path('notifications/', get_notifications),
    path('notifications/<int:notif_id>/read/', mark_notification_read),
    path('posts/<int:post_id>/delete/', delete_post),
    path('users/<int:user_id>/suspend/', suspend_user),
]
