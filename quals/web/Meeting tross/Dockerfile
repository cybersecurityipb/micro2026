FROM node:18-alpine

WORKDIR /app

COPY package.json ./
RUN npm install --omit=dev --no-audit --no-fund

COPY . .

COPY docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh
RUN chmod +x /usr/local/bin/docker-entrypoint.sh

ENV PORT=3000

# Note: no EXPOSE — GZCTF maps its own port to the target container port
# regardless, and hardcoding it here has caused confusion before.

ENTRYPOINT ["docker-entrypoint.sh"]
# npm start seeds the database then boots the server — zero extra setup.
CMD ["npm", "start"]
