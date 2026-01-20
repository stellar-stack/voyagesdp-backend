from django.contrib import admin
from .models import Post,PostLike,Comment,PostShare

admin.site.register(Post)
admin.site.register(PostLike)
admin.site.register(Comment)
admin.site.register(PostShare)
