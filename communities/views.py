from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from api.models import User
from api.serializers import UserPublicSerializer

from .models import Community, CommunityMembership, CommunityModerator
from .serializers import CommunityListSerializer, CommunityDetailSerializer
from .permissions import IsCommunityAdmin
from .pagination import CommunityPagination


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_community(request):
    serializer = CommunityDetailSerializer(data=request.data)

    if serializer.is_valid():
        community = serializer.save(created_by=request.user)

        # auto join creator
        CommunityMembership.objects.create(
            user=request.user,
            community=community
        )

        return Response(serializer.data, status=201)

    return Response(serializer.errors, status=400)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_communities(request):
    queryset = Community.objects.all().order_by('-created_at')

    paginator = CommunityPagination()
    page = paginator.paginate_queryset(queryset, request)

    serializer = CommunityListSerializer(page, many=True)
    return paginator.get_paginated_response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def community_detail(request, id):
    community = get_object_or_404(Community, id=id)
    serializer = CommunityDetailSerializer(community)
    return Response(serializer.data)




@api_view(['POST'])
@permission_classes([IsAuthenticated])
def toggle_join_community(request):
    community_id = request.data.get('community_id')
    community = get_object_or_404(Community, id=community_id)

    membership, created = CommunityMembership.objects.get_or_create(
        user=request.user,
        community=community
    )

    if not created:
        membership.delete()
        return Response({'joined': False})

    return Response({'joined': True})




@api_view(['GET'])
@permission_classes([IsAuthenticated])
def community_members(request, id):
    community = get_object_or_404(Community, id=id)
    users = User.objects.filter(
        community_memberships__community=community
    )

    paginator = CommunityPagination()
    page = paginator.paginate_queryset(users, request)

    serializer = UserPublicSerializer(page, many=True)
    return paginator.get_paginated_response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_communities(request):
    communities = Community.objects.filter(
        members__user=request.user
    ).distinct()

    serializer = CommunityListSerializer(communities, many=True)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def assign_moderator(request, id):
    community = get_object_or_404(Community, id=id)

    if community.created_by != request.user:
        return Response({'detail': 'Not allowed'}, status=403)

    username = request.data.get('username')
    user = get_object_or_404(User, username=username)

    CommunityModerator.objects.get_or_create(
        user=user,
        community=community
    )

    return Response({'moderator_added': True})



