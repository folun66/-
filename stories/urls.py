from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('stories/<slug:slug>/', views.story_detail, name='story_detail'),
    path('stories/<slug:slug>/mark_read/', views.mark_story_read, name='mark_story_read'),
]
