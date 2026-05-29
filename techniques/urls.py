from django.urls import path
from . import views

app_name = 'techniques'

urlpatterns = [
    path('', views.technique_list, name='technique_list'),
    path('<int:technique_id>/', views.technique_detail, name='technique_detail'),
    path('<int:technique_id>/mark_theory/<str:section>/', views.mark_theory, name='mark_theory'),
    path('<int:technique_id>/test_submit/', views.test_submit, name='test_submit'),
    path('<int:technique_id>/lab_submit/', views.lab_submit, name='lab_submit'),
    path('threat-map/', views.threat_map, name='threat_map'),
]

