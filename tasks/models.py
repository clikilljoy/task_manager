from django.db import models


class Task(models.Model):
    """Одна задача, принадлежащая конкретному пользователю."""

    # Варианты приоритета: код в базе, подпись для интерфейса.
    LOW = 'L'
    NORMAL = 'N'
    HIGH = 'H'
    PRIORITY_CHOICES = [
        (LOW, 'Низкий'),
        (NORMAL, 'Обычный'),
        (HIGH, 'Высокий'),
    ]

    owner = models.ForeignKey(
        # Связь с пользователем; при удалении пользователя
        # удаляются и все его задачи.
        'auth.User',
        on_delete=models.CASCADE,
        verbose_name='Владелец',
    )
    title = models.CharField(
        max_length=200,
        verbose_name='Название',
    )
    description = models.TextField(
        blank=True,
        verbose_name='Описание',
    )
    date_added = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания',
    )
    due_date = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Срок выполнения',
    )
    priority = models.CharField(
        max_length=1,
        choices=PRIORITY_CHOICES,
        default=NORMAL,
        verbose_name='Приоритет',
    )
    completed = models.BooleanField(
        default=False,
        verbose_name='Выполнена',
    )

    class Meta:
        verbose_name = 'Задача'
        verbose_name_plural = 'Задачи'
        # Обратный порядок: новые задачи — наверху списка в админке.
        ordering = ['-date_added']

    def __str__(self):
        """Возвращает понятное название задачи."""
        return self.title
