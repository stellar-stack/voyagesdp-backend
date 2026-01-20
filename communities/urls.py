from django.urls import path
from .views import (
    create_community,
    list_communities,
    community_detail,
    toggle_join_community,
    community_members,
    my_communities,
    assign_moderator
)

urlpatterns = [
    path('create/', create_community),
    path('list/', list_communities),
    path('<int:id>/', community_detail),

    path('join/', toggle_join_community),
    path('<int:id>/members/', community_members),

    path('me/', my_communities),

    path('<int:id>/moderators/add/', assign_moderator),
]
