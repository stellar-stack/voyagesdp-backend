from django.contrib import admin
from django.urls import path,include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('api.urls')),

    path('api/communities/', include('communities.urls')),
    path('api/posts/', include('posts.urls')),
    path('api/moderator/', include('moderation.urls')),
    

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
