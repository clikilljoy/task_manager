"""Определяет схемы URL для задач."""
from django.urls import path

from . import views

app_name = 'tasks'

urlpatterns = [
    # Главная страница.
    path('', views.index, name='index'),
    # Список задач текущего пользователя.
    path('tasks/', views.task_list, name='task_list'),
    # Создание новой задачи.
    path('tasks/new/', views.task_create, name='task_create'),
    # Редактирование задачи.
    path('tasks/<int:task_id>/edit/', views.task_edit, name='task_edit'),
    # Удаление задачи (после подтверждения).
    path('tasks/<int:task_id>/delete/', views.task_delete, name='task_delete'),
    # Переключение состояния задачи (выполнена/в работе).
    path('tasks/<int:task_id>/toggle/', views.task_toggle, name='task_toggle'),
]
