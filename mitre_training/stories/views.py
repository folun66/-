from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Story, UserStoryProgress

def home(request):
    stories = Story.objects.all().order_by('-year')
    latest_story = stories.first()
    context = {'stories': stories, 'latest_story': latest_story}
    if request.user.is_authenticated:
        from techniques.models import UserTechniqueProgress, MitreTechnique
        total = MitreTechnique.objects.count()
        completed = UserTechniqueProgress.objects.filter(
            user=request.user,
            theory_what_completed=True,
            theory_how_completed=True,
            theory_examples_completed=True,
            theory_defense_completed=True,
            test_completed=True,
            lab_completed=True
        ).count()
        context['completed_techniques'] = completed
        context['total_techniques'] = total
    return render(request, 'home.html', context)

def story_detail(request, slug):
    story = get_object_or_404(Story, slug=slug)
    is_read = False
    if request.user.is_authenticated:
        progress, _ = UserStoryProgress.objects.get_or_create(user=request.user, story=story)
        is_read = progress.read_completed
    return render(request, 'stories/story_detail.html', {'story': story, 'is_read': is_read})

@login_required
def mark_story_read(request, slug):
    story = get_object_or_404(Story, slug=slug)
    progress, _ = UserStoryProgress.objects.get_or_create(user=request.user, story=story)
    if not progress.read_completed:
        progress.read_completed = True
        progress.save()
        messages.success(request, f'История "{story.title}" отмечена как прочитанная!')
    return redirect('story_detail', slug=slug)