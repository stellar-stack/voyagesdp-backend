from django.shortcuts import get_object_or_404, render
from rest_framework import status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated,IsAdminUser, AllowAny
from rest_framework.decorators import api_view, permission_classes,parser_classes

from posts.models import Post
from posts.serializers import PostSerializer, PostUpdateSerializer
from moderation.views import is_admin  

from .serializers import RegisterSerializer, UserAdminSerializer, UserPrivateSerializer, UserPublicSerializer
from .models import User
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from django.shortcuts import redirect
from rest_framework.pagination import PageNumberPagination
from rest_framework.parsers import MultiPartParser, FormParser

# Create your views here.

class CustomTokenObtainPairView(TokenObtainPairView):
    def post(self, request, *args, **kwargs):
    
        try:
            response = super().post(request, *args, **kwargs)
            tokens = response.data

            access = tokens.get('access')
            refresh = tokens.get('refresh')

            res = Response({'success':True})

            res.set_cookie(
                key="access_token",
                value=access,
                httponly=True,
                secure=True,
                samesite='None',
                path='/'
            )

            res.set_cookie(
                key="refresh_token",
                value=refresh,
                httponly=True,
                secure=True,
                samesite='None',
                path='/'
            )

            return res
        
        except Exception as e:
            print(e)
            return Response({'success': False, 'error': str(e)}, status=400)
    

class CustomTokenRefreshView(TokenRefreshView):
    def post(self, request, *args, **kwargs):
        try:
            refresh = request.COOKIES.get('refresh_token')
            request.data['refresh'] = refresh

            response = super().post(request, *args, **kwargs)
            access = response.data.get('access')

            res = Response({"refreshed":True})
        
            res.set_cookie(
            key="access_token",
            value=access,
            httponly=True,
            secure=True,
            samesite='None',
            path='/'
        )
            return res

        except:
            return Response({'success':False})





@api_view(['POST'])
@permission_classes([AllowAny])
@parser_classes([MultiPartParser, FormParser])
def register(request):
    
    username = request.data.get('username')
    if User.objects.filter(username=username).exists():
        return Response({'success': False, 'error': 'Username already exists'}, status=status.HTTP_400_BAD_REQUEST)
    
    serializer = RegisterSerializer(data=request.data)

    if serializer.is_valid():
        serializer.save()
        return Response(
            {'success': True, 'message': 'User registered successfully'},
            status=status.HTTP_201_CREATED
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )


from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout(request):
    
    try:
        res = Response()
        res.data = {"success":True}
        res.delete_cookie('access_token', path='/', samesite='None')
        res.delete_cookie('refresh_token', path='/', samesite='None')
        return res

    except:
        return Response({"success":False})



from .permissions import IsPostOwnerOrAdmin

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def edit_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)

    if not IsPostOwnerOrAdmin().has_object_permission(request, None, post):
        return Response({'error': 'Not allowed'}, status=403)

    serializer = PostUpdateSerializer(post, data=request.data, partial=True)
    serializer.is_valid(raise_exception=True)
    serializer.save()

    return Response(PostSerializer(post).data)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)

    if not IsPostOwnerOrAdmin().has_object_permission(request, None, post):
        return Response({'error': 'Not allowed'}, status=403)

    post.delete()
    return Response({'deleted': True})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_my_profile(request):
    serializer = UserPrivateSerializer(request.user)
    return Response(serializer.data)



@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_profile(request, username):
    user = get_object_or_404(User, username=username)

    if request.user.role == 'ADMIN':
        serializer = UserAdminSerializer(user)
    elif request.user == user:
        serializer = UserPrivateSerializer(user)
    else:
        serializer = UserPublicSerializer(user)

    return Response(serializer.data)


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_my_profile(request):
    serializer = UserPrivateSerializer(
        request.user,
        data=request.data,
        partial=True
    )
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data)



@api_view(['POST'])
@permission_classes([IsAuthenticated])
def toggle_follow(request):
    target_username = request.data.get('username')
    target_user = get_object_or_404(User, username=target_username)
    
    user = request.user

    if target_user in user.following.all():
        user.following.remove(target_user)
        following = False
    else:
        user.following.add(target_user)
        following = True

    return Response({'following': following})



@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_followers(request, username):
    user = get_object_or_404(User, username=username)
    followers = user.followers.all()  
    serializer = UserPublicSerializer(followers, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_following(request, username):
    user = get_object_or_404(User, username=username)
    following = user.following.all()  
    serializer = UserPublicSerializer(following, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def search_users(request):
    q = request.query_params.get('q', '')
    users = User.objects.filter(username__icontains=q).exclude(id=request.user.id)

    serializer = UserPublicSerializer(
        users,
        many=True,
        context={'request': request}  # ✅ REQUIRED
    )
    return Response(serializer.data)



from django.utils import timezone
from datetime import timedelta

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

    days = int(request.data.get("days", 0))

    if days not in [7, 30]:
        return Response(
            {"detail": "Invalid suspension duration"},
            status=status.HTTP_400_BAD_REQUEST
        )

    user.suspended_until = timezone.now() + timedelta(days=days)
    user.save()

    return Response(
        {
            "success": True,
            "message": f"User suspended for {days} days"
        },
        status=status.HTTP_200_OK
    )
