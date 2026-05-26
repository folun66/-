from django.db import models
from django.contrib.auth.models import User
from stories.models import Story

class MitreTactic(models.Model):
    name = models.CharField(max_length=100)
    external_id = models.CharField(max_length=20)
    description = models.TextField()
    order = models.IntegerField(default=0)
    class Meta: ordering = ['order']
    def __str__(self): return f"{self.external_id} - {self.name}"

class MitreTechnique(models.Model):
    technique_id = models.CharField(max_length=20)
    name = models.CharField(max_length=200)
    tactic = models.ForeignKey(MitreTactic, on_delete=models.CASCADE)
    description = models.TextField()
    url = models.CharField(max_length=500, blank=True)
    platforms = models.CharField(max_length=200, blank=True)
    
    theory_what = models.TextField(blank=True)
    theory_how = models.TextField(blank=True)
    theory_examples = models.TextField(blank=True)
    theory_defense = models.TextField(blank=True)
    
    # НОВЫЕ ПОЛЯ ДЛЯ ЛАБОРАТОРИИ
    lab_scenario = models.TextField(blank=True, help_text="Текст брифинга для лаборатории")
    lab_code = models.TextField(blank=True, help_text="Уязвимый код (будет отображаться моноширинным шрифтом)")
    lab_task = models.TextField(blank=True, help_text="Суть задачи для пользователя")
    lab_solution = models.CharField(max_length=200, blank=True, help_text="Ключевое слово или payload для прохождения")
    
    related_story = models.ForeignKey(Story, on_delete=models.SET_NULL, null=True, blank=True)
    def __str__(self): return f"{self.technique_id} - {self.name}"

# НОВАЯ МОДЕЛЬ ДЛЯ ТЕСТОВ
class QuizQuestion(models.Model):
    technique = models.ForeignKey(MitreTechnique, on_delete=models.CASCADE, related_name='questions')
    text = models.CharField(max_length=500, verbose_name="Текст вопроса")
    option_a = models.CharField(max_length=200)
    option_b = models.CharField(max_length=200)
    option_c = models.CharField(max_length=200)
    option_d = models.CharField(max_length=200)
    correct_option = models.CharField(max_length=1, choices=[('A','A'),('B','B'),('C','C'),('D','D')], verbose_name="Правильный ответ")
    
    def __str__(self): return self.text

class UserTechniqueProgress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    technique = models.ForeignKey(MitreTechnique, on_delete=models.CASCADE)
    theory_what_completed = models.BooleanField(default=False)
    theory_how_completed = models.BooleanField(default=False)
    theory_examples_completed = models.BooleanField(default=False)
    theory_defense_completed = models.BooleanField(default=False)
    test_completed = models.BooleanField(default=False)
    test_score = models.IntegerField(default=0)
    lab_completed = models.BooleanField(default=False)
    class Meta: unique_together = ['user', 'technique']
    def theory_progress_count(self): return sum([self.theory_what_completed, self.theory_how_completed, self.theory_examples_completed, self.theory_defense_completed])
    def is_fully_complete(self): return self.theory_progress_count() == 4 and self.test_completed and self.lab_completed