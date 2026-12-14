from django.contrib import admin

from .models import Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    """Отображение задач в административном интерфейсе."""

    list_display = ('title', 'owner', 'due_date', 'priority', 'completed')
    list_filter = ('priority', 'completed')
    search_fields = ('title', 'description')
