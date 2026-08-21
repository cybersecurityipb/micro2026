FROM node:24-alpine

WORKDIR /app

ENV NODE_ENV=production \
    DB_PATH=/tmp/oscorp.db

COPY package.json ./
RUN npm install --omit=dev

RUN addgroup -g 10001 challenge \
    && adduser -D -H -u 10001 -G challenge -s /sbin/nologin challenge

COPY server.js ./
COPY docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh

RUN chown -R root:root /app \
    && chmod -R 0555 /app \
    && chmod 0555 /usr/local/bin/docker-entrypoint.sh

USER 10001:10001
EXPOSE 8080

ENTRYPOINT ["/usr/local/bin/docker-entrypoint.sh"]
CMD ["node", "server.js"]
