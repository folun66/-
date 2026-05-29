from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import CustomUserCreationForm
from .models import UserProfile
from techniques.models import MitreTechnique, UserTechniqueProgress
from stories.models import Story, UserStoryProgress


def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserProfile.objects.get_or_create(user=user)
            login(request, user)
            messages.success(request, 'Регистрация успешна!')
            return redirect('stories:home')
    else:
        form = CustomUserCreationForm()
    return render(request, 'registration/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        user = authenticate(request, username=request.POST.get('username'), password=request.POST.get('password'))
        if user:
            UserProfile.objects.get_or_create(user=user)
            login(request, user)
            messages.success(request, 'Добро пожаловать!')
            return redirect('stories:home')
        messages.error(request, 'Неверное имя пользователя или пароль')
    return render(request, 'registration/login.html')


def logout_view(request):
    logout(request)
    messages.info(request, 'Вы вышли из системы')
    return redirect('stories:home')


@login_required
def profile(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    techniques_progress = []
    tracked_techniques = []
    total_theory_sections = 0
    completed_theory_sections = 0
    for technique in MitreTechnique.objects.select_related('tactic').order_by('tactic__order', 'technique_id'):
        try:
            progress = UserTechniqueProgress.objects.get(user=request.user, technique=technique)
        except UserTechniqueProgress.DoesNotExist:
            progress = None
        theory_done = progress.theory_progress_count() if progress else 0
        completed_theory_sections += theory_done
        total_theory_sections += 4
        item = {
            'technique': technique,
            'progress': progress,
            'theory_done': theory_done,
            'theory_total': 4,
            'test_done': progress.test_completed if progress else False,
            'lab_done': progress.lab_completed if progress else False,
            'is_complete': progress.is_fully_complete() if progress else False,
        }
        techniques_progress.append(item)
        if progress:
            tracked_techniques.append(item)

    stories_progress = []
    for story in Story.objects.all().order_by('-year'):
        try:
            progress = UserStoryProgress.objects.get(user=request.user, story=story)
        except UserStoryProgress.DoesNotExist:
            progress = None
        if progress and (progress.read_completed or progress.want_to_read):
            stories_progress.append({
                'story': story,
                'is_read': progress.read_completed,
                'want_to_read': progress.want_to_read,
            })

    total_techniques = MitreTechnique.objects.count()
    completed_techniques = profile.get_techniques_completed()
    completed_tests = profile.get_techniques_test_passed()
    completed_practice = UserTechniqueProgress.objects.filter(user=request.user, lab_completed=True).count()
    read_stories = UserStoryProgress.objects.filter(user=request.user, read_completed=True).count()
    total_stories = Story.objects.count()

    progress_percent = int((completed_techniques / total_techniques) * 100) if total_techniques else 0
    theory_percent = int((completed_theory_sections / total_theory_sections) * 100) if total_theory_sections else 0
    story_percent = int((read_stories / total_stories) * 100) if total_stories else 0
    continue_item = next((item for item in tracked_techniques if not item['is_complete']), None)

    context = {
        'profile': profile,
        'techniques_progress': techniques_progress,
        'tracked_techniques': tracked_techniques,
        'stories_progress': stories_progress,
        'total_techniques': total_techniques,
        'completed_techniques': completed_techniques,
        'completed_tests': completed_tests,
        'completed_practice': completed_practice,
        'read_stories': read_stories,
        'total_stories': total_stories,
        'progress_percent': progress_percent,
        'theory_percent': theory_percent,
        'story_percent': story_percent,
        'continue_item': continue_item,
        'tracked_techniques_count': len(tracked_techniques),
        'saved_stories_count': len(stories_progress),
    }
    return render(request, 'users/profile.html', context)
