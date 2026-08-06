FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    DB_PATH=/tmp/antinrml.db \
    FLAG_FILE=/tmp/.antinrml-flag

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN groupadd --gid 10001 challenge \
    && useradd --uid 10001 --gid 10001 --no-create-home --shell /usr/sbin/nologin challenge

COPY app.py .
COPY static ./static
COPY docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh

RUN chown -R root:root /app \
    && chmod -R 0555 /app \
    && chmod 0555 /usr/local/bin/docker-entrypoint.sh

USER 10001:10001
EXPOSE 5000

# Production server (single worker keeps the per-process random secrets and the
# ephemeral SQLite consistent; threads handle concurrency). See README to scale.
ENTRYPOINT ["/usr/local/bin/docker-entrypoint.sh"]
CMD ["gunicorn", "-w", "1", "--threads", "8", "-b", "0.0.0.0:5000", "--access-logfile", "-", "app:app"]
