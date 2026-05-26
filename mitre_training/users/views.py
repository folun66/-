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
            UserProfile.objects.create(user=user)
            login(request, user)
            messages.success(request, 'Регистрация успешна!')
            return redirect('home')
    else:
        form = CustomUserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, 'Добро пожаловать!')
            return redirect('home')
        else:
            messages.error(request, 'Неверное имя пользователя или пароль')
    return render(request, 'registration/login.html')

def logout_view(request):
    logout(request)
    messages.info(request, 'Вы вышли из системы')
    return redirect('home')

@login_required
def profile(request):
    techniques = MitreTechnique.objects.all()
    techniques_progress = []
    for technique in techniques:
        try:
            p = UserTechniqueProgress.objects.get(user=request.user, technique=technique)
            techniques_progress.append({
                'technique': technique,
                'progress': p,
                'theory_done': p.theory_progress_count(),
                'theory_total': 4,
                'test_done': p.test_completed,
                'lab_done': p.lab_completed,
                'is_complete': p.is_fully_complete()
            })
        except UserTechniqueProgress.DoesNotExist:
            techniques_progress.append({
                'technique': technique,
                'progress': None,
                'theory_done': 0,
                'theory_total': 4,
                'test_done': False,
                'lab_done': False,
                'is_complete': False
            })
    stories_progress = []
    for story in Story.objects.all():
        try:
            p = UserStoryProgress.objects.get(user=request.user, story=story)
            stories_progress.append({'story': story, 'is_read': p.read_completed})
        except UserStoryProgress.DoesNotExist:
            stories_progress.append({'story': story, 'is_read': False})
    context = {
        'profile': request.user.userprofile,
        'techniques_progress': techniques_progress,
        'stories_progress': stories_progress,
        'total_techniques': techniques.count(),
        'completed_techniques': request.user.userprofile.get_techniques_completed(),
    }
    return render(request, 'users/profile.html', context)