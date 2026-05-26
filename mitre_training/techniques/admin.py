from django.contrib import admin
from .models import MitreTactic, MitreTechnique, UserTechniqueProgress, QuizQuestion

@admin.register(MitreTactic)
class MitreTacticAdmin(admin.ModelAdmin):
    list_display = ('external_id', 'name', 'order')

@admin.register(MitreTechnique)
class MitreTechniqueAdmin(admin.ModelAdmin): 
    list_display = ('technique_id', 'name', 'tactic')

# Делаем вопросы отдельным удобным разделом!
@admin.register(QuizQuestion)
class QuizQuestionAdmin(admin.ModelAdmin):
    list_display = ('text', 'technique', 'correct_option')
    list_filter = ('technique',)