from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .models import MitreTechnique, UserTechniqueProgress, MitreTactic
from stories.models import Story


def _split_lab_steps(text):
    return [line.strip(" -\t") for line in text.splitlines() if line.strip(" -\t")]


def technique_list(request):
    tactics = MitreTactic.objects.prefetch_related('mitretechnique_set').all()
    total_techniques = 0
    if request.user.is_authenticated:
        progress_map = {
            p.technique_id: p for p in UserTechniqueProgress.objects.filter(user=request.user)
        }
        for tactic in tactics:
            for tech in tactic.mitretechnique_set.all():
                tech.progress = progress_map.get(tech.id)
                total_techniques += 1
    else:
        for tactic in tactics:
            for tech in tactic.mitretechnique_set.all():
                total_techniques += 1
    return render(request, 'techniques/technique_list.html', {
        'tactics': tactics,
        'total_techniques': total_techniques,
    })


def technique_detail(request, technique_id=None, pk=None):
    technique_id = technique_id or pk
    technique = get_object_or_404(
        MitreTechnique.objects.select_related('tactic', 'related_story').prefetch_related('questions', 'story_set'),
        id=technique_id,
    )
    questions = technique.questions.all()
    progress = None
    if request.user.is_authenticated:
        progress, _ = UserTechniqueProgress.objects.get_or_create(user=request.user, technique=technique)

    related_story_map = {}
    if technique.related_story_id:
        related_story_map[technique.related_story_id] = technique.related_story
    for story in technique.story_set.all():
        related_story_map[story.id] = story
    related_stories = sorted(related_story_map.values(), key=lambda story: (-story.year, story.title))

    current_story = None
    from_story_slug = request.GET.get('from_story')
    if from_story_slug:
        current_story = next((story for story in related_stories if story.slug == from_story_slug), None)
    if current_story is None and len(related_stories) == 1:
        current_story = related_stories[0]

    lab_steps = _split_lab_steps(technique.lab_task) if technique.lab_task else []
    context = {
        'technique': technique,
        'questions': questions,
        'progress': progress,
        'related_stories': related_stories,
        'current_story': current_story,
        'lab_steps': lab_steps,
        'lab_ready': bool(technique.lab_scenario or technique.lab_code or technique.lab_task),
    }
    return render(request, 'techniques/technique_detail.html', context)


@login_required
@require_POST
def mark_theory(request, technique_id, section):
    technique = get_object_or_404(MitreTechnique, id=technique_id)
    progress, _ = UserTechniqueProgress.objects.get_or_create(user=request.user, technique=technique)
    section_fields = {
        'what': 'theory_what_completed',
        'how': 'theory_how_completed',
        'examples': 'theory_examples_completed',
        'defense': 'theory_defense_completed',
    }

    if section == 'all':
        for field_name in section_fields.values():
            setattr(progress, field_name, True)
        messages.success(request, "Теория отмечена как изученная.")
    elif section in section_fields:
        setattr(progress, section_fields[section], True)
        messages.success(request, "Раздел теории отмечен как изученный.")
    else:
        messages.error(request, "Не удалось найти этот раздел теории.")

    progress.save()
    return redirect('techniques:technique_detail', technique_id=technique_id)


@require_POST
def test_submit(request, technique_id):
    technique = get_object_or_404(MitreTechnique, id=technique_id)
    questions = technique.questions.all()
    correct_answers_count = 0
    total_questions = questions.count()

    for question in questions:
        selected_option = request.POST.get(f'question_{question.id}')
        if selected_option == question.correct_option:
            correct_answers_count += 1

    if request.user.is_authenticated:
        progress, _ = UserTechniqueProgress.objects.get_or_create(user=request.user, technique=technique)
    else:
        progress = None

    if correct_answers_count == total_questions and total_questions > 0:
        messages.success(request, f"Тест пройден! ({correct_answers_count}/{total_questions})")
        if progress:
            progress.test_completed = True
            progress.test_score = correct_answers_count
            progress.save()
    else:
        messages.error(request, f"Ошибка. Правильных ответов: {correct_answers_count} из {total_questions}.")
        if progress:
            progress.test_score = correct_answers_count
            progress.save()
    return redirect('techniques:technique_detail', technique_id=technique_id)


@require_POST
def lab_submit(request, technique_id):
    technique = get_object_or_404(MitreTechnique, id=technique_id)
    user_answer = request.POST.get('lab_answer', '').strip()
    expected_answer = technique.lab_solution.strip()

    if request.user.is_authenticated:
        progress, _ = UserTechniqueProgress.objects.get_or_create(user=request.user, technique=technique)
    else:
        progress = None

    if expected_answer and user_answer.casefold() == expected_answer.casefold():
        messages.success(request, "Практическая работа успешно выполнена. Флаг принят.")
        if progress:
            progress.lab_completed = True
            progress.save()
    else:
        messages.error(request, "Флаг не принят. Проверьте вывод, артефакт и условия задания.")
        if progress:
            progress.lab_completed = False
            progress.save()
    return redirect('techniques:technique_detail', technique_id=technique_id)


def threat_map(request):
    tactics = MitreTactic.objects.prefetch_related('mitretechnique_set').order_by('order')
    stories = Story.objects.all().order_by('year')
    techniques = MitreTechnique.objects.select_related('tactic', 'related_story').prefetch_related('story_set')

    technique_story_map = {}
    for technique in techniques:
        story_ids = set(technique.story_set.values_list('id', flat=True))
        if technique.related_story_id:
            story_ids.add(technique.related_story_id)
        technique_story_map[technique.id] = story_ids

    linked_story_ids = set()
    linked_technique_ids = set()
    for technique_id, story_ids in technique_story_map.items():
        if story_ids:
            linked_technique_ids.add(technique_id)
            linked_story_ids.update(story_ids)

    max_story_count = max((len(ids) for ids in technique_story_map.values()), default=0)
    heatmap_tactics = []
    for tactic in tactics:
        tactic_techniques = []
        for technique in tactic.mitretechnique_set.all():
            story_count = len(technique_story_map.get(technique.id, set()))
            intensity = int((story_count / max_story_count) * 100) if max_story_count else 0
            tactic_techniques.append({
                'technique': technique,
                'story_count': story_count,
                'intensity': intensity,
            })
        heatmap_tactics.append({
            'tactic': tactic,
            'techniques': tactic_techniques,
            'linked_count': sum(1 for item in tactic_techniques if item['story_count']),
        })

    top_techniques = sorted(
        [
            {
                'technique': technique,
                'story_count': len(technique_story_map.get(technique.id, set())),
                'has_lab': bool(technique.lab_scenario or technique.lab_task),
                'risk': 'Высокий' if len(technique_story_map.get(technique.id, set())) else 'Средний',
            }
            for technique in techniques
        ],
        key=lambda item: (item['story_count'], item['has_lab'], item['technique'].technique_id),
        reverse=True,
    )[:5]
    threat_nodes = sorted(
        [
            {
                'technique': technique,
                'story_count': len(technique_story_map.get(technique.id, set())),
                'risk': 'Высокий' if len(technique_story_map.get(technique.id, set())) >= 3 else 'Средний',
            }
            for technique in techniques
            if len(technique_story_map.get(technique.id, set()))
        ],
        key=lambda item: (item['technique'].tactic.order, item['story_count'], item['technique'].technique_id),
    )
    timeline = []
    for story in stories:
        story_techniques = []
        seen_ids = set()
        for technique in story.techniques.select_related('tactic').all():
            seen_ids.add(technique.id)
            story_techniques.append(technique)
        for technique in techniques:
            if technique.related_story_id == story.id and technique.id not in seen_ids:
                story_techniques.append(technique)
        timeline.append({
            'story': story,
            'techniques': story_techniques,
        })

    total_stories = stories.count()
    total_techniques = techniques.count()
    linked_stories = len(linked_story_ids)
    linked_techniques = len(linked_technique_ids)
    coverage_percent = int((linked_techniques / total_techniques) * 100) if total_techniques else 0

    context = {
        'total_stories': total_stories,
        'total_techniques': total_techniques,
        'linked_stories': linked_stories,
        'linked_techniques': linked_techniques,
        'coverage_percent': coverage_percent,
        'heatmap_tactics': heatmap_tactics,
        'threat_nodes': threat_nodes,
        'top_techniques': top_techniques,
        'timeline': timeline,
    }
    return render(request, 'techniques/threat_map.html', context)

