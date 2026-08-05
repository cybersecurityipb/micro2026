FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .
COPY static ./static

ENV DB_PATH=/tmp/antinrml.db
EXPOSE 5000

# Production server (single worker keeps the per-process random secrets and the
# ephemeral SQLite consistent; threads handle concurrency). See README to scale.
CMD ["gunicorn", "-w", "1", "--threads", "8", "-b", "0.0.0.0:5000", "--access-logfile", "-", "app:app"]
