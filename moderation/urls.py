# moderation/urls.py
from django.urls import path
from .views import (
    get_notifications,
    mark_notification_read,
    my_moderator_info,
    create_report,
    list_reports,
    resolve_report
)

urlpatterns = [
    # Moderator info
    path('me/', my_moderator_info, name='my_moderator_info'),

    # Reports
    path('reports/create/', create_report, name='create_report'),
    path('reports/', list_reports, name='list_reports'),
    path('reports/<int:report_id>/resolve/', resolve_report, name='resolve_report'),

     path('notifications/', get_notifications, name='get_notifications'),
    path('notifications/<int:notif_id>/read/', mark_notification_read, name='mark_notification_read'),
]
