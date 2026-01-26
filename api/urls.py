
from django.contrib import admin
from django.urls import path
from .views import CustomTokenObtainPairView,CustomTokenRefreshView, logout,register,get_my_profile,get_user_profile, suspend_user,toggle_follow,get_followers,get_following,search_users, update_my_profile

urlpatterns = [
    path('token/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', CustomTokenRefreshView.as_view(), name='token_refresh'),

    path('register/', register, name='register'),

    path('users/me/', get_my_profile, name='get uesrs'),
    path('users/search/', search_users, name='search_users'),
    path('users/follow/', toggle_follow, name='user_detail'),

    path('users/<str:username>/', get_user_profile, name='user_detail'),
    path('users/<str:username>/followers/', get_followers, name='user_detail'),
    path('users/<str:username>/following/', get_following, name='user_detail'),

    path('users/me/update/', update_my_profile),
    path('logout/', logout),
    path('users/<user_id>/suspend/', suspend_user)


]
