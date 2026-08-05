FROM python:3.12-slim

WORKDIR /app

COPY src/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/app.py .
COPY src/templates ./templates

RUN useradd -m -d /app -s /usr/sbin/nologin ctf && \
    chown -R ctf:ctf /app
USER ctf

ENV DB_PATH=/tmp/itfest26_babysqli.db

EXPOSE 5000

CMD ["python3", "app.py"]
