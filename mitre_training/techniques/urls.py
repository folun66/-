from django.urls import path
from . import views
from . import views

# Силовое внедрение функции threat_map на случай багов сохранения
if not hasattr(views, 'threat_map'):
    def dynamic_threat_map(request):
        from django.shortcuts import render
        return render(request, 'techniques/threat_map.html')
    views.threat_map = dynamic_threat_map

urlpatterns = [
    path('', views.technique_list, name='technique_list'),
    path('<int:technique_id>/', views.technique_detail, name='technique_detail'),
    path('<int:technique_id>/test_submit/', views.test_submit, name='test_submit'),
    path('<int:technique_id>/lab_submit/', views.lab_submit, name='lab_submit'),
]