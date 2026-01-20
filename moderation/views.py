# moderation/views.py
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404

from .models import Moderator, Report
from .serializers import ModeratorSerializer, NotificationSerializer, ReportSerializer, ReportCreateSerializer

# -------------------
# Moderator APIs
# -------------------
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_moderator_info(request):
    """Get info about logged-in moderator"""
    moderator = get_object_or_404(Moderator, user=request.user)
    serializer = ModeratorSerializer(moderator)
    return Response(serializer.data)


# -------------------
# Report APIs
# -------------------
# moderation/views.py
from .models import Notification

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_report(request):
    """User reports a post"""
    serializer = ReportCreateSerializer(
        data=request.data, context={'request': request}
    )
    serializer.is_valid(raise_exception=True)
    report = serializer.save(reported_by=request.user)

    post = report.post
    reported_user = report.reported_user

    # Notify the user whose post was reported
    Notification.objects.create(
        user=reported_user,
        post=post,
        notif_type='REPORT_USER',
        message=f"Your post '{post.caption or post.content[:20]}' was reported."
    )

    # Notify all moderators of the community
    moderators = post.community.moderators.all()
    for mod in moderators:
        Notification.objects.create(
            user=mod.user,
            post=post,
            notif_type='REPORT_MODERATOR',
            message=f"New report for post '{post.caption or post.content[:20]}' in your community."
        )

    return Response({'success': True, 'report': ReportSerializer(report).data}, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_reports(request):
    """List reports for communities the moderator manages"""
    moderator = get_object_or_404(Moderator, user=request.user)
    reports = Report.objects.filter(
        post__community__in=moderator.communities.all()
    ).order_by('-created_at')
    serializer = ReportSerializer(reports, many=True)
    return Response(serializer.data)


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def resolve_report(request, report_id):
    """Resolve a report (Moderator/Admin only)"""
    moderator = get_object_or_404(Moderator, user=request.user)
    report = get_object_or_404(
        Report,
        id=report_id,
        post__community__in=moderator.communities.all()
    )
    report.status = 'RESOLVED'
    report.save()
    serializer = ReportSerializer(report)
    return Response(serializer.data)


# moderation/views.py

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_notifications(request):
    notifications = request.user.notifications.all()
    serializer = NotificationSerializer(notifications, many=True)
    return Response(serializer.data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def mark_notification_read(request, notif_id):
    notif = get_object_or_404(Notification, id=notif_id, user=request.user)
    notif.is_read = True
    notif.save()
    return Response({'success': True})

