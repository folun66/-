from django.db import models
from django.contrib.auth.models import User
from techniques.models import MitreTechnique, UserTechniqueProgress
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.user.username
    def get_techniques_total(self): return MitreTechnique.objects.count()
    def get_techniques_completed(self):
        return UserTechniqueProgress.objects.filter(
            user=self.user, theory_what_completed=True, theory_how_completed=True,
            theory_examples_completed=True, theory_defense_completed=True,
            test_completed=True, lab_completed=True
        ).count()
    def get_techniques_test_passed(self):
        return UserTechniqueProgress.objects.filter(user=self.user, test_completed=True).count()
