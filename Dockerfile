# ── Etapa base ──────────────────────────────────────────────────────────────
FROM python:3.12-slim-bookworm

# Herramientas de compilación + libvips + openslide (para .svs/.ndpi/etc.)
RUN apt-get update && apt-get install -y --no-install-recommends \
        gcc \
        python3-dev \
        pkg-config \
        libvips-dev \
        openslide-tools \
        libopenslide-dev \
        libjpeg-dev \
        libpng-dev \
        libtiff-dev \
    && rm -rf /var/lib/apt/lists/*

# ── Dependencias Python ──────────────────────────────────────────────────────
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ── Código de la app ─────────────────────────────────────────────────────────
COPY app.py .

# Carpetas de trabajo generadas en tiempo de ejecución
RUN mkdir -p uploads output

# ── Arranque ─────────────────────────────────────────────────────────────────
# Railway inyecta $PORT automáticamente
# 1 worker + 4 threads: permite procesar conversiones en background sin perder estado
CMD gunicorn \
        --workers 1 \
        --threads 4 \
        --timeout 0 \
        --bind "0.0.0.0:${PORT:-8080}" \
        app:app
