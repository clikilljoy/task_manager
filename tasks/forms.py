from django import forms

from .models import Task


class TaskForm(forms.ModelForm):
    """Форма создания и редактирования задачи.

    Поля owner и date_added недоступны пользователю:
    владелец назначается автоматически в представлении,
    дата создания проставляется моделью.
    """

    class Meta:
        model = Task
        fields = ['title', 'description', 'due_date', 'priority', 'completed']
        widgets = {
            # Удобный выбор даты и времени в браузере (HTML5).
            'due_date': forms.DateTimeInput(
                attrs={'type': 'datetime-local'},
                format='%Y-%m-%dT%H:%M',
            ),
            'description': forms.Textarea(
                attrs={'rows': 4},
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Позволяет принимать значение вида 2026-11-20T14:30
        # из виджета datetime-local в дополнение к формату Django.
        self.fields['due_date'].input_formats = [
            '%Y-%m-%dT%H:%M',
            '%Y-%m-%d %H:%M',
            '%Y-%m-%d %H:%M:%S',
        ]
