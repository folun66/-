from django.db import models
from django.contrib.auth.models import User


class Story(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    year = models.IntegerField()
    background = models.TextField()
    what_happened = models.TextField()
    impact = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    techniques = models.ManyToManyField(
        'techniques.MitreTechnique',
        blank=True,
        verbose_name="Связанные техники",
    )

    def __str__(self):
        return self.title


class UserStoryProgress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    story = models.ForeignKey(Story, on_delete=models.CASCADE)
    read_completed = models.BooleanField(default=False)
    want_to_read = models.BooleanField(default=False)

    class Meta:
        unique_together = ['user', 'story']
