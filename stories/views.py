from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .models import Story, UserStoryProgress


def home(request):
    stories = Story.objects.all().order_by('-year')
    latest_story = stories.first()
    try:
        from techniques.models import MitreTechnique

        total_techniques = MitreTechnique.objects.count()
        featured_techniques = MitreTechnique.objects.select_related('tactic').order_by('tactic__order', 'technique_id')[:3]
    except Exception:
        total_techniques = 0
        featured_techniques = []

    context = {
        'stories': stories,
        'latest_story': latest_story,
        'total_techniques': total_techniques,
        'featured_techniques': featured_techniques,
    }

    if request.user.is_authenticated:
        try:
            from techniques.models import UserTechniqueProgress

            total_techs = total_techniques
            completed_techs = UserTechniqueProgress.objects.filter(
                user=request.user,
                theory_what_completed=True,
                theory_how_completed=True,
                theory_examples_completed=True,
                theory_defense_completed=True,
                test_completed=True,
                lab_completed=True,
            ).count()
        except Exception:
            total_techs, completed_techs = 0, 0

        total_stories = Story.objects.count()
        read_stories = UserStoryProgress.objects.filter(user=request.user, read_completed=True).count()

        tech_percent = int((completed_techs / total_techs) * 100) if total_techs > 0 else 0
        story_percent = int((read_stories / total_stories) * 100) if total_stories > 0 else 0

        context.update({
            'completed_techniques': completed_techs,
            'total_techniques': total_techs,
            'tech_percent': tech_percent,
            'read_stories': read_stories,
            'total_stories': total_stories,
            'story_percent': story_percent,
        })
    return render(request, 'home.html', context)


def story_list(request):
    stories = Story.objects.prefetch_related('techniques__tactic').all().order_by('-year')
    stories_data = []
    saved_stories_count = 0
    read_stories_count = 0
    years = []

    from techniques.models import MitreTechnique

    extra_related = {}
    for technique in MitreTechnique.objects.select_related('tactic', 'related_story').exclude(related_story=None):
        extra_related.setdefault(technique.related_story_id, []).append(technique)

    if request.user.is_authenticated:
        user_progress = UserStoryProgress.objects.filter(user=request.user)
        read_ids = {p.story_id for p in user_progress if p.read_completed}
        want_ids = {p.story_id for p in user_progress if p.want_to_read}

        for story in stories:
            status = None
            if story.id in read_ids:
                status = 'read'
                read_stories_count += 1
            elif story.id in want_ids:
                status = 'want'
            if status:
                saved_stories_count += 1
            route_techniques = list(story.techniques.all()) + extra_related.get(story.id, [])
            route_techniques = sorted(
                {tech.id: tech for tech in route_techniques}.values(),
                key=lambda tech: (tech.tactic.order, tech.technique_id),
            )
            stories_data.append({'story': story, 'status': status, 'route_techniques': route_techniques})
            if story.year not in years:
                years.append(story.year)
    else:
        for story in stories:
            route_techniques = list(story.techniques.all()) + extra_related.get(story.id, [])
            route_techniques = sorted(
                {tech.id: tech for tech in route_techniques}.values(),
                key=lambda tech: (tech.tactic.order, tech.technique_id),
            )
            stories_data.append({'story': story, 'status': None, 'route_techniques': route_techniques})
            if story.year not in years:
                years.append(story.year)

    return render(request, 'stories/story_list.html', {
        'stories_data': stories_data,
        'saved_stories_count': saved_stories_count,
        'read_stories_count': read_stories_count,
        'years': years,
    })


def story_detail(request, slug):
    story = get_object_or_404(Story, slug=slug)
    from techniques.models import MitreTechnique, UserTechniqueProgress

    technique_ids = set(story.techniques.values_list('id', flat=True))
    technique_ids.update(
        MitreTechnique.objects.filter(related_story=story).values_list('id', flat=True)
    )
    related_techniques = MitreTechnique.objects.filter(id__in=technique_ids).select_related('tactic').order_by(
        'tactic__order',
        'technique_id',
    )
    is_read = False
    want_to_read = False
    if request.user.is_authenticated:
        progress, _ = UserStoryProgress.objects.get_or_create(user=request.user, story=story)
        is_read = progress.read_completed
        want_to_read = progress.want_to_read
        progress_map = {
            item.technique_id: item
            for item in UserTechniqueProgress.objects.filter(user=request.user, technique__in=related_techniques)
        }
        for technique in related_techniques:
            technique.user_progress = progress_map.get(technique.id)
            if technique.user_progress and technique.user_progress.is_fully_complete():
                technique.route_status = 'completed'
                technique.route_status_label = 'Тема пройдена'
            elif technique.user_progress:
                technique.route_status = 'progress'
                technique.route_status_label = 'В процессе'
            else:
                technique.route_status = 'new'
                technique.route_status_label = 'Не изучена'

    return render(request, 'stories/story_detail.html', {
        'story': story,
        'is_read': is_read,
        'want_to_read': want_to_read,
        'related_techniques': related_techniques,
    })


@login_required
@require_POST
def mark_story_read(request, slug):
    story = get_object_or_404(Story, slug=slug)
    progress, _ = UserStoryProgress.objects.get_or_create(user=request.user, story=story)
    progress.read_completed = not progress.read_completed
    if progress.read_completed:
        progress.want_to_read = False
    progress.save()
    return redirect('stories:story_detail', slug=slug)


@login_required
@require_POST
def toggle_want_to_read(request, slug):
    story = get_object_or_404(Story, slug=slug)
    progress, _ = UserStoryProgress.objects.get_or_create(user=request.user, story=story)
    progress.want_to_read = not progress.want_to_read
    if progress.want_to_read:
        progress.read_completed = False
    progress.save()
    return redirect('stories:story_detail', slug=slug)
