####################################################################
# Stage 1: install dependencies (kept separate so the final image
# never contains npm's cache, devDependencies, or build tooling)
####################################################################
FROM node:18-alpine AS deps

WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --omit=dev --no-audit --no-fund

####################################################################
# Stage 2: runtime image
####################################################################
FROM node:18-alpine

# util-linux provides setpriv (drop root -> unprivileged user in entrypoint)
RUN apk add --no-cache util-linux \
    && addgroup -S -g 10001 shadowoffice \
    && adduser  -S -D -H -u 10001 -G shadowoffice -s /sbin/nologin shadowoffice

WORKDIR /app

COPY --from=deps /app/node_modules ./node_modules
COPY package.json server.js ./
COPY src ./src
COPY public ./public

# Placeholder data dir. It's re-populated by `seed.js` on every container
# start (see docker-entrypoint.sh) so it must be writable at runtime, but
# owned/locked-down at build time.
RUN mkdir -p /app/data \
    && chown -R root:root /app \
    && chmod -R 0555 /app \
    && chown shadowoffice:shadowoffice /app/data \
    && chmod 0700 /app/data

COPY docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh
RUN chmod 0555 /usr/local/bin/docker-entrypoint.sh

EXPOSE 3000

# Entrypoint must start as root only to: (1) materialize GZCTF_FLAG into
# the FLAG env var, (2) generate a random per-instance JWT_SECRET, and
# (3) fix ownership of the writable /app/data tmpfs mount. It then drops
# permanently to the unprivileged `shadowoffice` user before exec'ing CMD.
ENTRYPOINT ["/usr/local/bin/docker-entrypoint.sh"]
CMD ["sh", "-c", "node src/seed.js && exec node server.js"]
