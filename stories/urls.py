from django.urls import path
from . import views

app_name = 'stories'

urlpatterns = [
    path('', views.home, name='home'),
    path('stories/', views.story_list, name='story_list'),
    path('stories/<slug:slug>/', views.story_detail, name='story_detail'),
    path('stories/<slug:slug>/mark_read/', views.mark_story_read, name='mark_story_read'),
    path('stories/<slug:slug>/want_to_read/', views.toggle_want_to_read, name='toggle_want_to_read'),
]