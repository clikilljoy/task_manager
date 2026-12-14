from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Task


class TaskTests(TestCase):
    """Проверки обязательных требований задания."""

    def setUp(self):
        # Два пользователя: владелец задачи и «другой» пользователь.
        self.owner = User.objects.create_user(
            username='owner', password='SecretPass123',
        )
        self.other = User.objects.create_user(
            username='other', password='OtherSecret123',
        )
        self.task = Task.objects.create(
            owner=self.owner,
            title='Купить хлеб',
            description='Батон и булки',
            due_date=timezone.now() + timedelta(days=1),
            priority=Task.NORMAL,
        )
        # Убираем шум: у задачи фиксированная дата создания.
        self.list_url = reverse('tasks:task_list')
        self.edit_url = reverse('tasks:task_edit', args=[self.task.id])
        self.delete_url = reverse('tasks:task_delete', args=[self.task.id])
        self.toggle_url = reverse('tasks:task_toggle', args=[self.task.id])

    # 1. Необходимость авторизации.
    def test_anonymous_is_redirected_to_login(self):
        """Аноним на /tasks/ перенаправляется на страницу входа."""
        response = self.client.get(self.list_url)
        self.assertRedirects(
            response,
            reverse('users:login') + '?next=' + self.list_url,
        )

    # 2. Фильтрация списка по владельцу.
    def test_list_shows_only_own_tasks(self):
        """В списке видны только задачи текущего пользователя."""
        other_task = Task.objects.create(
            owner=self.other, title='Чужая задача',
        )
        self.client.force_login(self.owner)
        response = self.client.get(self.list_url)
        self.assertContains(response, self.task.title)
        self.assertNotContains(response, other_task.title)

    # 3. Автоматическое назначение владельца при создании.
    def test_create_assigns_current_user_as_owner(self):
        """Созданная через форму задача связывается с request.user."""
        self.client.force_login(self.owner)
        response = self.client.post(
            reverse('tasks:task_create'),
            {
                'title': 'Новая задача',
                'description': 'Проверка владельца',
                'due_date': (timezone.now() + timedelta(days=2))
                .strftime('%Y-%m-%dT%H:%M'),
                'priority': Task.HIGH,
            },
        )
        self.assertRedirects(response, self.list_url)
        task = Task.objects.get(title='Новая задача')
        self.assertEqual(task.owner, self.owner)

    # 4. Запрет изменения чужой задачи.
    def test_other_user_cannot_edit_task(self):
        """Чужой пользователь при редактировании получает 404."""
        self.client.force_login(self.other)
        response = self.client.post(
            self.edit_url, {'title': 'Взломано'},
        )
        self.assertEqual(response.status_code, 404)
        self.task.refresh_from_db()
        self.assertEqual(self.task.title, 'Купить хлеб')

    # 5. Запрет удаления чужой задачи.
    def test_other_user_cannot_delete_task(self):
        """Чужой пользователь при удалении получает 404."""
        self.client.force_login(self.other)
        response = self.client.post(self.delete_url)
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Task.objects.filter(id=self.task.id).exists())

    # 6. Ответ 404 для отсутствующего ID.
    def test_missing_task_returns_404(self):
        """Несуществующий ID даёт 404, а не 500."""
        self.client.force_login(self.owner)
        missing_edit = reverse('tasks:task_edit', args=[99999])
        missing_delete = reverse('tasks:task_delete', args=[99999])
        missing_toggle = reverse('tasks:task_toggle', args=[99999])
        self.assertEqual(self.client.get(missing_edit).status_code, 404)
        self.assertEqual(self.client.post(missing_delete).status_code, 404)
        self.assertEqual(self.client.post(missing_toggle).status_code, 404)

    # 7. Переключение состояния задачи.
    def test_toggle_switches_completed(self):
        """POST переключает задачу в выполненную и обратно."""
        self.client.force_login(self.owner)
        self.client.post(self.toggle_url)
        self.task.refresh_from_db()
        self.assertTrue(self.task.completed)
        self.client.post(self.toggle_url)
        self.task.refresh_from_db()
        self.assertFalse(self.task.completed)

    # 8. Невозможность удаления через GET.
    def test_delete_requires_post(self):
        """GET-запрос на удаление не удаляет задачу."""
        self.client.force_login(self.owner)
        response = self.client.get(self.delete_url)
        self.assertEqual(response.status_code, 200)  # страница подтверждения
        self.assertTrue(Task.objects.filter(id=self.task.id).exists())


class ExtraSafetyTests(TestCase):
    """Дополнительные проверки защиты (не обязательны, но важны)."""

    def setUp(self):
        self.owner = User.objects.create_user(
            username='owner', password='SecretPass123',
        )
        self.other = User.objects.create_user(
            username='other', password='OtherSecret123',
        )
        self.task = Task.objects.create(
            owner=self.owner, title='Задача владельца',
        )
        self.toggle_url = reverse('tasks:task_toggle', args=[self.task.id])
        self.list_url = reverse('tasks:task_list')

    def test_toggle_requires_post(self):
        """GET на переключение состояния отклоняется (405)."""
        self.client.force_login(self.owner)
        response = self.client.get(self.toggle_url)
        self.assertEqual(response.status_code, 405)
        self.task.refresh_from_db()
        self.assertFalse(self.task.completed)

    def test_toggle_of_foreign_task_returns_404(self):
        """Переключение чужой задачи — 404, состояние не меняется."""
        self.client.force_login(self.other)
        response = self.client.post(self.toggle_url)
        self.assertEqual(response.status_code, 404)
        self.task.refresh_from_db()
        self.assertFalse(self.task.completed)

    def test_logout_get_is_rejected(self):
        """GET-запрос на выход не завершает сеанс (только POST)."""
        self.client.force_login(self.owner)
        response = self.client.get(reverse('users:logout'))
        self.assertEqual(response.status_code, 405)
        self.assertIn('_auth_user_id', self.client.session)

    def test_invalid_due_date_shows_form_error(self):
        """Некорректный срок приводит к ошибке формы, а не к 500."""
        self.client.force_login(self.owner)
        response = self.client.post(
            reverse('tasks:task_create'),
            {'title': 'С датой-ошибкой', 'due_date': 'не-дата'},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'error')

    def test_registration_creates_and_logs_in_user(self):
        """Регистрация создаёт пользователя и сразу выполняет вход."""
        response = self.client.post(
            reverse('users:register'),
            {
                'username': 'newbie',
                'password1': 'ComplicatedPass2026',
                'password2': 'ComplicatedPass2026',
            },
        )
        self.assertRedirects(response, self.list_url)
        self.assertTrue(User.objects.filter(username='newbie').exists())
        self.assertIn('_auth_user_id', self.client.session)


class SortingTests(TestCase):
    """Проверка рекомендуемого порядка списка задач."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='sorter', password='SecretPass123',
        )
        now = timezone.now()
        # deliberately created in "wrong" order to test sorting:
        self.low_no_due = Task.objects.create(
            owner=self.user, title='Низкий без срока', priority=Task.LOW,
        )
        self.done_high = Task.objects.create(
            owner=self.user, title='Выполненная', priority=Task.HIGH,
            completed=True,
        )
        self.high_later = Task.objects.create(
            owner=self.user, title='Высокий позже',
            priority=Task.HIGH, due_date=now + timedelta(days=5),
        )
        self.normal_sooner = Task.objects.create(
            owner=self.user, title='Обычный раньше',
            priority=Task.NORMAL, due_date=now + timedelta(days=1),
        )
        self.high_sooner = Task.objects.create(
            owner=self.user, title='Высокий раньше',
            priority=Task.HIGH, due_date=now + timedelta(days=2),
        )

    def test_recommended_order(self):
        """Невыполненные впереди; высокий приоритет впереди;
        ближайший срок первым; без срока — в конце."""
        self.client.force_login(self.user)
        response = self.client.get(reverse('tasks:task_list'))
        tasks = list(response.context['page_obj'].object_list)
        self.assertEqual(
            [t.title for t in tasks],
            [
                'Высокий раньше',      # высокий, срок +2 дня
                'Высокий позже',       # высокий, срок +5 дней
                'Обычный раньше',      # обычный, срок +1 день
                'Низкий без срока',    # низкий, без срока
                'Выполненная',        # выполненные — в самом конце
            ],
        )

    def test_search_and_filters(self):
        """Фильтры и поиск работают вместе."""
        self.client.force_login(self.user)
        response = self.client.get(
            reverse('tasks:task_list') + '?filter=completed',
        )
        self.assertEqual(
            [t.title for t in response.context['page_obj'].object_list],
            ['Выполненная'],
        )
        response = self.client.get(
            reverse('tasks:task_list') + '?q=высокий',
        )
        titles = [t.title for t in response.context['page_obj'].object_list]
        self.assertEqual(titles.count('Высокий раньше'), 1)
        self.assertEqual(titles.count('Высокий позже'), 1)
        self.assertNotIn('Выполненная', titles)
