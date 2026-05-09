FROM python:3.12-slim

WORKDIR /app

# pdfplumber depende de pdfminer que depende de algumas libs do sistema
RUN apt-get update && apt-get install -y --no-install-recommends \
  libpoppler-cpp-dev \
  && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Coleta os estáticos para o WhiteNoise servir (usando produção para gerar manifesto)
ENV DJANGO_SETTINGS_MODULE=config.settings.production
RUN SECRET_KEY=build-only-key python manage.py collectstatic --noinput

EXPOSE 8000

# Migra, carrega dados (se existir) e inicia o servidor
CMD python manage.py migrate && \
    (python manage.py loaddata data/core_dump.json || echo "loaddata falhou ou arquivo nao existe") && \
    gunicorn config.wsgi:application --bind 0.0.0.0:${PORT:-8000}