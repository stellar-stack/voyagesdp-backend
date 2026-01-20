# moderation/serializers.py
from rest_framework import serializers
from .models import Moderator, Notification, Report
from api.serializers import UserPublicSerializer
from posts.serializers import PostSerializer

# Moderator serializer
class ModeratorSerializer(serializers.ModelSerializer):
    user = UserPublicSerializer(read_only=True)
    communities = serializers.StringRelatedField(many=True)

    class Meta:
        model = Moderator
        fields = ('id', 'user', 'communities')

# Report serializer for listing and viewing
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

# Report serializer for creating new reports
class ReportCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Report
        fields = ('post', 'reported_user', 'reason')

    def validate(self, data):
        if data['reported_user'] == self.context['request'].user:
            raise serializers.ValidationError("You cannot report yourself")
        return data


# moderation/serializers.py
class NotificationSerializer(serializers.ModelSerializer):
    post = PostSerializer(read_only=True)

    class Meta:
        model = Notification
        fields = ('id', 'user', 'post', 'notif_type', 'message', 'is_read', 'created_at')
