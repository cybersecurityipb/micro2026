FROM node:20-bookworm-slim

ENV DEBIAN_FRONTEND=noninteractive \
    PUPPETEER_SKIP_DOWNLOAD=true \
    PYTHONUNBUFFERED=1 \
    WEB_HOST=http://127.0.0.1:5000 \
    BOT_URL=http://127.0.0.1:3000/visit \
    BOT_BIND=127.0.0.1

RUN apt-get update && apt-get install -y --no-install-recommends \
        ca-certificates curl gnupg dumb-init \
        python3 python3-venv \
        fonts-liberation libxss1 \
    && install -m 0755 -d /etc/apt/keyrings \
    && curl -fsSL https://dl.google.com/linux/linux_signing_key.pub \
       | gpg --dearmor -o /etc/apt/keyrings/google-chrome.gpg \
    && echo "deb [arch=amd64 signed-by=/etc/apt/keyrings/google-chrome.gpg] http://dl.google.com/linux/chrome/deb/ stable main" \
       > /etc/apt/sources.list.d/google-chrome.list \
    && apt-get update \
    && apt-get install -y --no-install-recommends google-chrome-stable \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /srv

COPY app/requirements.txt /srv/app/requirements.txt
RUN python3 -m venv /srv/venv \
    && /srv/venv/bin/pip install --no-cache-dir --upgrade pip \
    && /srv/venv/bin/pip install --no-cache-dir -r /srv/app/requirements.txt

COPY bot/package.json /srv/bot/package.json
RUN cd /srv/bot && npm install --omit=dev

COPY app/ /srv/app/
COPY bot/ /srv/bot/
COPY entrypoint.sh /srv/entrypoint.sh
RUN chmod 0755 /srv/entrypoint.sh \
    && useradd --create-home --uid 10001 --shell /usr/sbin/nologin ctf \
    && chown -R ctf:ctf /home/ctf

USER ctf

EXPOSE 5000

HEALTHCHECK --interval=15s --timeout=4s --start-period=15s --retries=4 \
  CMD python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/api/health', timeout=3)" || exit 1

STOPSIGNAL SIGTERM
ENTRYPOINT ["/usr/bin/dumb-init", "--"]
CMD ["/srv/entrypoint.sh"]
