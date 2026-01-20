from django.urls import path
from .views import (
    create_post,
    get_feed,
    community_feed,
    toggle_like,
    add_comment,
    get_comments,
    edit_post,
    delete_post,
    share_post,
)

urlpatterns = [
    # Posts
    path('create/', create_post, name='create-post'),
    path('feed/', get_feed, name='post-feed'),
    path('community/<int:community_id>/', community_feed, name='community-feed'),

    # Likes / Shares
    path('like/', toggle_like, name='toggle-like'),
    path('share/', share_post, name='share-post'),

    # Comments
    path('comment/', add_comment, name='add-comment'),
    path('<int:post_id>/comments/', get_comments, name='get-comments'),

    # Edit / Delete
    path('<int:post_id>/edit/', edit_post, name='edit-post'),
    path('<int:post_id>/delete/', delete_post, name='delete-post'),
]
