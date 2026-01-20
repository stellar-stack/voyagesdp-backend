# posts/serializers.py
from rest_framework import serializers
from .models import Post, Comment
from api.serializers import UserPublicSerializer

class PostCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        fields = (
            'caption',
            'content',
            'post_type',
            'community',
            'image',
            'video',
        )

    def validate(self, data):
        post_type = data.get('post_type')

        if post_type == 'TEXT':
            if not data.get('content') and not data.get('caption'):
                raise serializers.ValidationError(
                    "Text post must have content or caption."
                )

        elif post_type == 'IMAGE':
            if not data.get('image'):
                raise serializers.ValidationError(
                    "Image is required for IMAGE post."
                )

        elif post_type == 'VIDEO':
            if not data.get('video'):
                raise serializers.ValidationError(
                    "Video is required for VIDEO post."
                )

        else:
            raise serializers.ValidationError("Invalid post type.")

        return data




class PostSerializer(serializers.ModelSerializer):
    user = UserPublicSerializer(read_only=True)
    community = serializers.StringRelatedField()
    likes_count = serializers.SerializerMethodField()
    comments_count = serializers.SerializerMethodField()
    shares_count = serializers.SerializerMethodField()

    image = serializers.ImageField(read_only=True)
    video = serializers.FileField(read_only=True)

    class Meta:
        model = Post
        fields = (
            'id',
            'user',
            'caption',
            'content',
            'image',
            'video',
            'post_type',
            'community',
            'likes_count',
            'comments_count',
            'shares_count',
            'created_at',
        )

    def get_likes_count(self, obj):
        return obj.likes.count()

    def get_comments_count(self, obj):
        return obj.comments.count()

    def get_shares_count(self, obj):
        return obj.shares.count()


class PostUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        fields = (
            'caption',
            'content',
        )

    def validate(self, data):
        if not data:
            raise serializers.ValidationError(
                "At least one field must be updated"
            )
        return data



class CommentSerializer(serializers.ModelSerializer):
    user = UserPublicSerializer(read_only=True)

    class Meta:
        model = Comment
        fields = (
            'id',
            'user',
            'content',
            'created_at',
        )


