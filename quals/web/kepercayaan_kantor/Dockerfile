FROM node:18-slim

# --- deps: python3 (untuk web), chrome (untuk bot), supervisord ------------
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       python3 python3-pip python3-venv \
       supervisor wget gnupg ca-certificates openssl \
    && wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | gpg --dearmor -o /usr/share/keyrings/googlechrome-linux-keyring.gpg \
    && sh -c 'echo "deb [arch=amd64 signed-by=/usr/share/keyrings/googlechrome-linux-keyring.gpg] http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google.list' \
    && apt-get update \
    && apt-get install -y --no-install-recommends \
       google-chrome-stable fonts-ipafont-gothic fonts-wqy-zenhei fonts-thai-tlwg fonts-kacst fonts-freefont-ttf libxss1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# --- python (flask) side -----------------------------------------------------
COPY requirements.txt ./requirements.txt
RUN pip3 install --no-cache-dir --break-system-packages -r requirements.txt gunicorn

# --- node (bot) side ----------------------------------------------------------
COPY package*.json ./
ENV PUPPETEER_SKIP_DOWNLOAD=true
RUN npm install --omit=dev

# --- app source ----------------------------------------------------------------
COPY app.py .
COPY bot.js .
COPY templates ./templates
COPY static ./static

COPY supervisord.conf /etc/supervisor/conf.d/supervisord.conf
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

RUN useradd -m ctf \
    && mkdir -p /var/log/supervisor /app/run \
    && chown -R ctf:ctf /app /var/log/supervisor

USER ctf

# Hanya port ini yang perlu di-expose di GZCTF. Bot (3000) TIDAK di-expose,
# hanya bisa dijangkau lewat 127.0.0.1 dari dalam container yang sama.
EXPOSE 5000

ENTRYPOINT ["/entrypoint.sh"]
