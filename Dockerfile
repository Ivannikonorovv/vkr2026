# Dockerfile для облачного развёртывания
FROM python:3.11-slim

# Установка рабочей директории
WORKDIR /app

# Установка системных зависимостей
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Копирование файлов зависимостей
COPY server/requirements.txt /app/server/requirements.txt
COPY requirements.txt /app/requirements.txt

# Установка Python зависимостей
RUN pip install --no-cache-dir -r /app/server/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Копирование исходного кода
COPY . /app/

# Переменные окружения
ENV PYTHONUNBUFFERED=1
ENV PORT=8000
ENV HOST=0.0.0.0

# Открытие порта
EXPOSE 8000

# Команда запуска
CMD ["python", "server/api.py"]


