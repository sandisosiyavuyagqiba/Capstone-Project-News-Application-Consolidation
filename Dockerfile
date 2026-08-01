# Run the News Application in a self-contained Docker container.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV USE_SQLITE=True
ENV DJANGO_DEBUG=True
ENV DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential default-libmysqlclient-dev pkg-config \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["sh", "-c", "python manage.py migrate && python manage.py create_roles && python manage.py runserver 0.0.0.0:8000"]
