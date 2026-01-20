from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework.pagination import PageNumberPagination

from .models import Post, PostLike, Comment, PostShare
from .serializers import (
    PostSerializer,
    PostCreateSerializer,
    CommentSerializer,
    PostUpdateSerializer
)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_post(request):
    serializer = PostCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    post = serializer.save(user=request.user)

    return Response(
        PostSerializer(post).data,
        status=status.HTTP_201_CREATED
    )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_feed(request):
    posts = Post.objects.select_related(
        'user', 'community'
    ).prefetch_related(
        'likes', 'comments', 'shares'
    ).order_by('-created_at')

    paginator = PageNumberPagination()
    paginated_posts = paginator.paginate_queryset(posts, request)

    serializer = PostSerializer(paginated_posts, many=True)
    return paginator.get_paginated_response(serializer.data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def toggle_like(request):
    post_id = request.data.get('post_id')

    if not post_id:
        return Response(
            {'error': 'post_id is required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    post = get_object_or_404(Post, id=post_id)

    like, created = PostLike.objects.get_or_create(
        user=request.user,
        post=post
    )

    if not created:
        like.delete()
        return Response({'liked': False})

    return Response({'liked': True})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_comment(request):
    post_id = request.data.get('post_id')
    content = request.data.get('content')

    if not post_id:
        return Response(
            {'error': 'post_id is required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    if not content:
        return Response(
            {'error': 'Comment content is required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    post = get_object_or_404(Post, id=post_id)

    comment = Comment.objects.create(
        user=request.user,
        post=post,
        content=content
    )

    serializer = CommentSerializer(comment)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_comments(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    comments = post.comments.all().order_by('-created_at')

    paginator = PageNumberPagination()
    paginated = paginator.paginate_queryset(comments, request)

    serializer = CommentSerializer(paginated, many=True)
    return paginator.get_paginated_response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def community_feed(request, community_id):
    posts = Post.objects.filter(
        community_id=community_id
    ).select_related('user').order_by('-created_at')

    paginator = PageNumberPagination()
    paginated = paginator.paginate_queryset(posts, request)

    serializer = PostSerializer(paginated, many=True)
    return paginator.get_paginated_response(serializer.data)


@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def edit_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)

    # Permission check
    if post.user_id != request.user.id and request.user.role != 'ADMIN':
        return Response(
            {'error': 'You do not have permission to edit this post'},
            status=status.HTTP_403_FORBIDDEN
        )

    serializer = PostUpdateSerializer(
        post,
        data=request.data,
        partial=True
    )
    serializer.is_valid(raise_exception=True)
    serializer.save()

    return Response(PostSerializer(post).data)



@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)

    # Permission check
    if post.user_id != request.user.id and request.user.role != 'ADMIN':
        return Response(
            {'error': 'You do not have permission to delete this post'},
            status=status.HTTP_403_FORBIDDEN
        )

    post.delete()
    return Response(
        {'deleted': True},
        status=status.HTTP_204_NO_CONTENT
    )



@api_view(['POST'])
@permission_classes([IsAuthenticated])
def share_post(request):
    post_id = request.data.get('post_id')

    if not post_id:
        return Response(
            {'error': 'post_id is required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    post = get_object_or_404(Post, id=post_id)

    PostShare.objects.get_or_create(
        user=request.user,
        post=post
    )

    return Response({'shared': True})
