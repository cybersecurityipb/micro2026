FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends socat \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --system --gid 10001 challenge \
    && useradd --system --uid 10001 --gid challenge \
        --home-dir /app --shell /usr/sbin/nologin challenge

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY service.py .
COPY private/instance.json ./instance.json
COPY docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh

RUN chown -R root:root /app \
    && chmod 0555 /app /app/service.py /usr/local/bin/docker-entrypoint.sh \
    && chmod 0444 /app/instance.json

USER challenge

ENTRYPOINT ["/usr/local/bin/docker-entrypoint.sh"]
CMD ["socat", "-dd", "TCP-LISTEN:5000,reuseaddr,fork,max-children=4", "EXEC:timeout -s KILL 300 python3 /app/service.py,stderr"]
