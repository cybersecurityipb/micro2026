FROM node:22-slim

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci --omit=dev --no-audit --no-fund

COPY . .

COPY docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh
RUN chmod +x /usr/local/bin/docker-entrypoint.sh

ENV PORT=3000

# No EXPOSE — GZCTF maps its own port to the target container port
# regardless of what's declared here.

ENTRYPOINT ["docker-entrypoint.sh"]
CMD ["node", "server.js"]
