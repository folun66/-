from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include(('stories.urls', 'stories'), namespace='stories')),
    path('techniques/', include(('techniques.urls', 'techniques'), namespace='techniques')),
    path('users/', include(('users.urls', 'users'), namespace='users')),
]