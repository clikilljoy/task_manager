# Task Manager

Веб-приложение для управления личными задачами. Проект основан на исходном коде, предоставленном автором, и подготовлен к локальному запуску с помощью Docker.

## Возможности

- Регистрация и авторизация пользователей.
- Создание, редактирование и удаление задач.
- Установка сроков выполнения и приоритетов.
- Отметка задач как выполненных.
- Просмотр списка собственных задач.
- Административная панель Django.

## Технологии

- Python 3.12
- Django 5.2
- SQLite
- Bootstrap
- Gunicorn
- WhiteNoise
- Docker и Docker Compose

## Запуск проекта

### 1. Подготовка

Установите Docker Desktop и запустите его.

### 2. Настройка окружения

Создайте файл `.env` на основе `.env.example` и укажите необходимые параметры:

- `DJANGO_SECRET_KEY` — секретный ключ Django.
- `DJANGO_DEBUG` — режим отладки.
- `DJANGO_ALLOWED_HOSTS` — разрешённые домены.
- `APP_PORT` — локальный порт приложения.

Не публикуйте файл `.env` и не размещайте в репозитории секретные ключи.

### 3. Запуск

В терминале из корневой папки проекта выполните:

```powershell
docker compose up -d --build
```

После запуска приложение будет доступно по адресу:

[http://localhost:8001](https://processes-submitted-effects-subsidiaries.trycloudflare.com/users/register/)

Если используется другой порт, укажите его значение из `.env`.

### 4. Создание администратора

Выполните:

```powershell
docker compose exec web python manage.py createsuperuser
```

Следуйте инструкциям в терминале.

Панель администратора:

[http://localhost:8001/admin/](https://processes-submitted-effects-subsidiaries.trycloudflare.com/admin/login/?next=/admin/)

## Тестирование

Для запуска автоматических тестов:

```powershell
docker compose run --build --rm --entrypoint python web manage.py test
```

## Остановка приложения

```powershell
docker compose down
```

## Структура проекта

- `task_manager/` — настройки и конфигурация Django.
- `tasks/` — приложение управления задачами.
- `users/` — регистрация и работа с пользователями.
- `Dockerfile` — сборка Docker-образа.
- `compose.yaml` — конфигурация Docker Compose.
- `requirements.txt` — зависимости Python.
- `manage.py` — утилита управления Django.

## Происхождение проекта

Исходный код проекта предоставлен его автором для использования и дальнейшей доработки. Текущая версия включает локальную настройку окружения и подготовку к запуску через Docker.
