from rest_framework import serializers
from .models import Community
from api.serializers import UserPublicSerializer


class CommunityListSerializer(serializers.ModelSerializer):
    members_count = serializers.SerializerMethodField()
    created_by = serializers.StringRelatedField()

    class Meta:
        model = Community
        fields = (
            'id',
            'name',
            'about',
            'created_by',
            'members_count',
            'created_at',
        )

    def get_members_count(self, obj):
        return obj.members.count()


class CommunityDetailSerializer(serializers.ModelSerializer):
    created_by = serializers.StringRelatedField(read_only=True)
    members_count = serializers.SerializerMethodField()
    moderators = serializers.SerializerMethodField()

    class Meta:
        model = Community
        fields = (
            'id',
            'name',
            'about',
            'created_by',
            'members_count',
            'moderators',
            'created_at',
        )

    def get_members_count(self, obj):
        return obj.members.count()

    def get_moderators(self, obj):
        users = [m.user for m in obj.moderators.all()]
        return UserPublicSerializer(users, many=True).data
