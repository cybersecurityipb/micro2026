FROM node:24-alpine

WORKDIR /app

ENV NODE_ENV=production \
    DB_PATH=/tmp/oscorp.db

COPY package.json ./
RUN npm install --omit=dev

RUN addgroup -g 10001 challenge \
    && adduser -D -H -u 10001 -G challenge -s /sbin/nologin challenge

COPY server.js ./

RUN chown -R root:root /app \
    && chmod -R 0555 /app

USER 10001:10001
EXPOSE 8080

CMD ["node", "server.js"]
