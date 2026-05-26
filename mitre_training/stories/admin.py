from django.contrib import admin
from .models import Story, UserStoryProgress

@admin.register(Story)
class StoryAdmin(admin.ModelAdmin):
    prepopulated_fields = {'slug': ('title',)}
    list_display = ('title', 'year', 'created_at')

@admin.register(UserStoryProgress)
class UserStoryProgressAdmin(admin.ModelAdmin):
    list_display = ('user', 'story', 'read_completed')