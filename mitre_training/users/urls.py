from django.urls import path
from django.contrib.auth.views import LoginView, LogoutView
from . import views # Если у тебя тут есть свои вьюхи, например для регистрации

urlpatterns = [
    # Встроенный вход Django (укажи свой шаблон, если он у тебя называется иначе)
    path('login/', LoginView.as_view(template_name='users/login.html'), name='login'),
    
    # Встроенный выход Django (next_page='/' вернет пользователя на главную страницу после выхода)
    path('logout/', LogoutView.as_view(next_page='/'), name='logout'),
    
    # Твоя функция регистрации (если она есть во views.py)
    # path('register/', views.register, name='register'), 
]