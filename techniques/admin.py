from django.contrib import admin
from .models import MitreTactic, MitreTechnique, UserTechniqueProgress, QuizQuestion

class QuizQuestionInline(admin.StackedInline):
    model = QuizQuestion
    extra = 5  # Показываем 5 пустых полей для вопросов сразу

@admin.register(MitreTactic)
class MitreTacticAdmin(admin.ModelAdmin):
    list_display = ('external_id', 'name', 'order')

@admin.register(MitreTechnique)
class MitreTechniqueAdmin(admin.ModelAdmin): 
    list_display = ('technique_id', 'name', 'tactic', 'url')
    search_fields = ('technique_id', 'name', 'url')
    inlines = [QuizQuestionInline]  # МАГИЯ: Встраиваем вопросы прямо в технику!

@admin.register(UserTechniqueProgress)
class UserTechniqueProgressAdmin(admin.ModelAdmin):
    list_display = ('user', 'technique', 'test_score', 'lab_completed')
