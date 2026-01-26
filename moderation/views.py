# moderation/views.py
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404

from api.models import User
from .models import Report, Notification
from .serializers import (
    ReportSerializer,
    ReportCreateSerializer,
    NotificationSerializer
)


# 🔑 SINGLE SOURCE OF TRUTH
def is_admin(user):
    return user.role in ["ADMIN", "MODERATOR"]




# -------------------
# Report APIs
# -------------------
from rest_framework.exceptions import ValidationError

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_report(request):
    serializer = ReportCreateSerializer(
        data=request.data,
        context={'request': request}
    )
    serializer.is_valid(raise_exception=True)

    post = serializer.validated_data['post']
    user = request.user

    # ✅ PREVENT MULTIPLE REPORTS (ADDED)
    if Report.objects.filter(post=post, reported_by=user).exists():
        raise ValidationError("You have already reported this post.")

    # ✅ EXISTING LOGIC (UNCHANGED)
    report = serializer.save(
        reported_by=user,
        reported_user=post.user
    )

    reported_user = post.user

    # 🔔 Notify post owner
    Notification.objects.create(
        user=reported_user,
        post=post,
        notif_type='REPORT_USER',
        message="Your post has been reported and is under review."
    )

    # 🔔 Notify ALL admins & moderators
    admins = User.objects.filter(role__in=["ADMIN", "MODERATOR"])
    for admin in admins:
        Notification.objects.create(
            user=admin,
            post=post,
            notif_type='REPORT_ADMIN',
            message="A new post report requires review."
        )

    return Response(
        {
            "success": True,
            "report": ReportSerializer(report).data
        },
        status=status.HTTP_201_CREATED
    )



@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_reports(request):
    if not is_admin(request.user):
        return Response(
            {"detail": "Not authorized"},
            status=status.HTTP_403_FORBIDDEN
        )

    reports = (
        Report.objects
        .select_related("post", "reported_by", "reported_user")
        .order_by('-created_at')
    )

    return Response(ReportSerializer(reports, many=True).data)



@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def resolve_report(request, report_id):
    if not is_admin(request.user):
        return Response(
            {"detail": "Not authorized"},
            status=status.HTTP_403_FORBIDDEN
        )

    report = get_object_or_404(Report, id=report_id)
    report.status = 'RESOLVED'
    report.save()

    return Response(ReportSerializer(report).data)


# -------------------
# Notification APIs
# -------------------
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_notifications(request):
    notifications = request.user.notifications.all()
    return Response(NotificationSerializer(notifications, many=True).data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def mark_notification_read(request, notif_id):
    notif = get_object_or_404(
        Notification,
        id=notif_id,
        user=request.user
    )
    notif.is_read = True
    notif.save()
    return Response({"success": True})


from posts.models import Post

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_post(request, post_id):
    if not is_admin(request.user):
        return Response(
            {"detail": "Not authorized"},
            status=status.HTTP_403_FORBIDDEN
        )

    post = get_object_or_404(Post, id=post_id)

    # ✅ Auto-resolve all reports related to this post
    Report.objects.filter(post=post, status="PENDING").update(
        status="RESOLVED"
    )

    post.delete()

    return Response(
        {
            "success": True,
            "message": "Post deleted and related reports resolved"
        },
        status=status.HTTP_200_OK
    )




@api_view(['POST'])
@permission_classes([IsAuthenticated])
def suspend_user(request, user_id):
    if not is_admin(request.user):
        return Response(
            {"detail": "Not authorized"},
            status=status.HTTP_403_FORBIDDEN
        )

    user = get_object_or_404(User, id=user_id)

    if is_admin(user):
        return Response(
            {"detail": "Cannot suspend admin/moderator"},
            status=status.HTTP_400_BAD_REQUEST
        )

    user.is_active = False
    user.save()

    return Response(
        {"success": True, "message": "User suspended successfully"},
        status=status.HTTP_200_OK
    )
