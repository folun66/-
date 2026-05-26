import techniques.views
import os

# Спрашиваем сам Python, какой именно файл он сейчас использует
target_path = techniques.views.__file__

# Универсальный код, который переварит любое имя переменной (и pk, и technique_id)
omnipotent_code = """from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import MitreTechnique

def technique_list(request):
    techniques = MitreTechnique.objects.all()
    return render(request, 'techniques/technique_list.html', {'techniques': techniques})

def technique_detail(request, pk=None, technique_id=None, **kwargs):
    obj_id = pk or technique_id
    technique = get_object_or_404(MitreTechnique, id=obj_id)
    questions = technique.questions.all()
    return render(request, 'techniques/technique_detail.html', {'technique': technique, 'questions': questions})

def test_submit(request, pk=None, technique_id=None, **kwargs):
    obj_id = pk or technique_id
    if request.method == 'POST':
        technique = get_object_or_404(MitreTechnique, id=obj_id)
        questions = technique.questions.all()
        correct = sum(1 for q in questions if request.POST.get(f'question_{q.id}') == q.correct_option)
        total = questions.count()
        if correct == total and total > 0: 
            messages.success(request, f'Тест пройден! ({correct}/{total})')
        else: 
            messages.error(request, f'Ошибка. Правильных ответов: {correct} из {total}.')
        try: 
            return redirect('technique_detail', technique_id=obj_id)
        except: 
            return redirect('technique_detail', pk=obj_id)
    return redirect('technique_list')

def lab_submit(request, pk=None, technique_id=None, **kwargs):
    obj_id = pk or technique_id
    if request.method == 'POST':
        technique = get_object_or_404(MitreTechnique, id=obj_id)
        ans = request.POST.get('lab_answer', '').strip()
        if technique.lab_solution and ans == technique.lab_solution.strip(): 
            messages.success(request, 'Лабораторная работа успешно выполнена!')
        else: 
            messages.error(request, 'Неверный флаг/ответ для лабораторной работы.')
        try: 
            return redirect('technique_detail', technique_id=obj_id)
        except: 
            return redirect('technique_detail', pk=obj_id)
    return redirect('technique_list')

def threat_map(request):
    return render(request, 'techniques/threat_map.html')
"""

# Жестко перезаписываем правильный файл
with open(target_path, 'w', encoding='utf-8') as f:
    f.write(omnipotent_code)

print(f"\n>>> БИНГО! Я нашел и исправил файл вот здесь: {target_path} <<<")
