#!/bin/sh
# Точка входа Docker-контейнера «Менеджер задач».
# Скрипт запускается вместо прямой команды Gunicorn (см. ENTRYPOINT в Dockerfile).

# Остановить запуск, если любая команда завершится с ошибкой.
set -e

# Применить миграции базы данных (при первом запуске создают пустую схему).
python manage.py migrate --noinput

# Собрать статические файлы Django; их раздаёт WhiteNoise.
python manage.py collectstatic --noinput

# При первом запуске база пуста — загрузить демо-данные:
# суперпользователя admin / admin123 и его задачи с разными приоритетами.
# При последующих запусках (том уже содержит пользователей) шаг пропускается.
if ! python manage.py shell -c "import sys
from django.contrib.auth.models import User
sys.exit(0 if User.objects.exists() else 1)"; then
    echo "Первый запуск: загружаю демо-данные (admin / admin123)."
    python manage.py loaddata demo_data
fi

# exec делает Gunicorn главным процессом контейнера (PID 1):
# тогда docker stop корректно завершает приложение.
exec gunicorn task_manager.wsgi:application \
    --bind 0.0.0.0:8000 \
    --workers 2 \
    --timeout 60
