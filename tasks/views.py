from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import models
from django.db.models import Case, Value, When
from django.http import HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import TaskForm
from .models import Task

# Сколько задач показывать на одной странице списка.
TASKS_PER_PAGE = 10

# Порядок приоритетов для сортировки: высокий, обычный, низкий.
PRIORITY_ORDER = Case(
    When(priority=Task.HIGH, then=Value(0)),
    When(priority=Task.NORMAL, then=Value(1)),
    When(priority=Task.LOW, then=Value(2)),
    default=Value(3),
    output_field=models.IntegerField(),
)


def index(request):
    """Главная страница с описанием приложения."""
    return render(request, 'tasks/index.html')


@login_required
def task_list(request):
    """Показывает только задачи текущего пользователя.

    Рекомендуемый порядок (см. задание): сначала невыполненные,
    среди них — высокий приоритет впереди обычного и низкого,
    затем — ближайший срок выполнения; задачи без срока — в конце.
    Дополнительно: фильтр, поиск и пагинация.
    """
    tasks = Task.objects.filter(owner=request.user)

    # Фильтр: все / активные / выполненные / просроченные.
    filter_name = request.GET.get('filter', 'all')
    now = timezone.now()
    if filter_name == 'active':
        tasks = tasks.filter(completed=False)
    elif filter_name == 'completed':
        tasks = tasks.filter(completed=True)
    elif filter_name == 'overdue':
        tasks = tasks.filter(completed=False, due_date__lt=now)
    else:
        filter_name = 'all'

    # Сортировка: задачи без срока идут после задач со сроком.
    tasks = (tasks
             .annotate(
                 priority_rank=PRIORITY_ORDER,
                 no_due=Case(
                     When(due_date__isnull=True, then=Value(1)),
                     default=Value(0),
                     output_field=models.IntegerField(),
                 ),
             )
             .order_by(
                 'completed',        # невыполненные — первыми
                 'priority_rank',    # высокий, обычный, низкий
                 'no_due',           # со сроком раньше, без срока — в конце
                 'due_date',         # ближайший срок — первым
                 '-date_added',      # из равных — более новая
             ))

    # Поиск по названию и описанию — после сортировки.
    # SQLite не учитывает регистр кириллицы в icontains, поэтому
    # сравнение выполняется на стороне Python — так поиск работает
    # одинаково и с русским, и с английским текстом.
    query = request.GET.get('q', '').strip()
    if query:
        query_lower = query.lower()
        tasks = [
            task for task in tasks
            if query_lower in task.title.lower()
            or query_lower in task.description.lower()
        ]

    # Пагинация (работает и с queryset, и со списком после поиска).
    paginator = Paginator(tasks, TASKS_PER_PAGE)
    page_obj = paginator.get_page(request.GET.get('page', 1))

    context = {
        'page_obj': page_obj,
        'filter': filter_name,
        'query': query,
        'now': now,
    }
    return render(request, 'tasks/task_list.html', context)


@login_required
def task_create(request):
    """Создаёт задачу; владельцем всегда становится текущий пользователь."""
    if request.method != 'POST':
        # Выводит пустую форму.
        form = TaskForm()
    else:
        form = TaskForm(data=request.POST)
        if form.is_valid():
            new_task = form.save(commit=False)
            # Поле owner недоступно в форме: назначаем вручную.
            new_task.owner = request.user
            new_task.save()
            messages.success(
                request, f'Задача «{new_task.title}» создана.',
            )
            return redirect('tasks:task_list')

    # Пустая или недействительная форма (ошибки — без 500).
    context = {'form': form, 'is_new': True}
    return render(request, 'tasks/task_form.html', context)


@login_required
def task_edit(request, task_id):
    """Редактирует задачу; доступно только её владельцу."""
    # Чужая или несуществующая задача — 404, а не 500.
    task = get_object_or_404(Task, id=task_id, owner=request.user)
    if request.method != 'POST':
        form = TaskForm(instance=task)
    else:
        form = TaskForm(instance=task, data=request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request, f'Задача «{task.title}» обновлена.',
            )
            return redirect('tasks:task_list')

    context = {'form': form, 'task': task}
    return render(request, 'tasks/task_form.html', context)


@login_required
def task_delete(request, task_id):
    """Удаляет задачу после подтверждения.

    GET только показывает страницу подтверждения;
    само удаление выполняется исключительно POST-запросом.
    """
    task = get_object_or_404(Task, id=task_id, owner=request.user)
    if request.method == 'POST':
        title = task.title
        task.delete()
        messages.success(request, f'Задача «{title}» удалена.')
        return redirect('tasks:task_list')

    # GET: страница с подтверждением, ничего не удаляем.
    context = {'task': task}
    return render(request, 'tasks/task_confirm_delete.html', context)


@login_required
def task_toggle(request, task_id):
    """Отмечает задачу выполненной и возвращает её в работу.

    Смена состояния выполняется только POST-запросом с CSRF-токеном.
    """
    # Проверка владельца выполняется до проверки метода,
    # чтобы для чужого ID ответ был 404 при любом способе запроса.
    task = get_object_or_404(Task, id=task_id, owner=request.user)
    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])

    task.completed = not task.completed
    task.save(update_fields=['completed'])
    if task.completed:
        messages.success(request, f'Задача «{task.title}» выполнена.')
    else:
        messages.info(request, f'Задача «{task.title}» снова в работе.')
    return redirect('tasks:task_list')
