from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import MitreTechnique, QuizQuestion, UserTechniqueProgress

def technique_list(request):
    techniques = MitreTechnique.objects.all()
    techniques_progress = []
    if request.user.is_authenticated:
        for tech in techniques:
            try:
                p = UserTechniqueProgress.objects.get(user=request.user, technique=tech)
            except UserTechniqueProgress.DoesNotExist:
                p = None
            techniques_progress.append({'technique': tech, 'progress': p})
    else:
        for tech in techniques:
            techniques_progress.append({'technique': tech, 'progress': None})
    return render(request, 'techniques/technique_list.html', {'techniques_progress': techniques_progress})

# Исправлено: принимаем technique_id
def technique_detail(request, technique_id=None, pk=None):
    technique_id = technique_id or pk
    technique = get_object_or_404(MitreTechnique, id=technique_id)
    questions = technique.questions.all()
    progress = None
    if request.user.is_authenticated:
        try:
            progress = UserTechniqueProgress.objects.get(user=request.user, technique=technique)
        except UserTechniqueProgress.DoesNotExist:
            progress = None
    context = {
        'technique': technique,
        'questions': questions,
        'progress': progress,
    }
    return render(request, 'techniques/technique_detail.html', context)

def test_submit(request, technique_id):
    if request.method == 'POST':
        technique = get_object_or_404(MitreTechnique, id=technique_id)
        questions = technique.questions.all()
        correct_answers_count = 0
        total_questions = questions.count()
        
        for q in questions:
            selected_option = request.POST.get(f'question_{q.id}')
            if selected_option == q.correct_option:
                correct_answers_count += 1
        
        if correct_answers_count == total_questions and total_questions > 0:
            messages.success(request, f"Тест пройден! ({correct_answers_count}/{total_questions})")
            if request.user.is_authenticated:
                progress, _ = UserTechniqueProgress.objects.get_or_create(user=request.user, technique=technique)
                progress.test_completed = True
                progress.test_score = correct_answers_count
                progress.save()
        else:
            messages.error(request, f"Ошибка. Правильных ответов: {correct_answers_count} из {total_questions}.")
            if request.user.is_authenticated:
                progress, _ = UserTechniqueProgress.objects.get_or_create(user=request.user, technique=technique)
                progress.test_score = correct_answers_count
                progress.save()
        return redirect('technique_detail', technique_id=technique_id)
    return redirect('technique_list')

def lab_submit(request, technique_id):
    if request.method == 'POST':
        technique = get_object_or_404(MitreTechnique, id=technique_id)
        user_answer = request.POST.get('lab_answer', '').strip()
        if technique.lab_solution and user_answer == technique.lab_solution.strip():
            messages.success(request, "Лабораторная работа успешно выполнена!")
        else:
            messages.error(request, "Неверный флаг/ответ для лабораторной работы.")
            
        # Исправлено: редирект с technique_id
        return redirect('technique_detail', technique_id=technique_id)
    return redirect('technique_list')

def threat_map(request):
    return render(request, 'techniques/threat_map.html')