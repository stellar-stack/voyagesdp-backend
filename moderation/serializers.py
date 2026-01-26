# moderation/serializers.py
from rest_framework import serializers
from .models import Report, Notification
from api.serializers import UserPublicSerializer
from posts.serializers import PostSerializer


class ReportSerializer(serializers.ModelSerializer):
    post = PostSerializer(read_only=True)
    reported_by = UserPublicSerializer(read_only=True)
    reported_user = UserPublicSerializer(read_only=True)

    class Meta:
        model = Report
        fields = (
            'id',
            'post',
            'reported_by',
            'reported_user',
            'reason',
            'status',
            'created_at',
        )


class ReportCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Report
        fields = ('post', 'reported_user', 'reason')

    def validate(self, attrs):
        request = self.context['request']
        post = attrs['post']

        if post.user == request.user:
            raise serializers.ValidationError("You cannot report your own post.")

        if Report.objects.filter(
            post=post,
            reported_by=request.user
        ).exists():
            raise serializers.ValidationError("You already reported this post.")

        return attrs


class NotificationSerializer(serializers.ModelSerializer):
    post = PostSerializer(read_only=True)

    class Meta:
        model = Notification
        fields = (
            'id',
            'user',
            'post',
            'notif_type',
            'message',
            'is_read',
            'created_at',
        )
