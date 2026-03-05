FROM python:3.12-slim AS builder

WORKDIR /install

# Устанавливаем build-essential для компиляции некоторых зависимостей
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Копируем requirements и собираем wheels
COPY requirements.txt requirements.txt
RUN pip install --upgrade pip
RUN pip wheel --wheel-dir /wheels -r requirements.txt

# Финальный образ
FROM python:3.12-slim

# Устанавливаем только необходимые runtime-зависимости
RUN apt-get update && apt-get install -y \
    curl \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Настройки Python
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Создаем непривилегированного пользователя
RUN useradd -m -u 1000 appuser

WORKDIR /app

# Копируем wheels из builder
COPY --from=builder /wheels /wheels

# Копируем requirements
COPY requirements.txt .

# Устанавливаем зависимости из wheels
RUN pip install --no-cache-dir --no-index --find-links=/wheels -r requirements.txt && \
    rm -rf /wheels

# Копируем код приложения
COPY --chown=appuser:appuser ./app ./app

# Переключаемся на непривилегированного пользователя
USER appuser

# Healthcheck для мониторинга
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Запускаем приложение
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]