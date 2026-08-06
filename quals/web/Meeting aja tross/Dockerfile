####################################################################
# Stage 1: install dependencies (kept separate so the final image
# never contains npm's cache, devDependencies, or build tooling)
####################################################################
FROM node:22-alpine AS deps

WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --omit=dev --no-audit --no-fund

####################################################################
# Stage 2: runtime image
####################################################################
FROM node:22-alpine

RUN addgroup -S -g 10001 shadowoffice \
    && adduser  -S -D -H -u 10001 -G shadowoffice -s /sbin/nologin shadowoffice

ENV NODE_ENV=production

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

USER 10001:10001

HEALTHCHECK --interval=10s --timeout=3s --start-period=10s --retries=5 \
    CMD node -e "fetch('http://127.0.0.1:3000/healthz').then(r=>{if(!r.ok)process.exit(1)}).catch(()=>process.exit(1))"

# Materialize the GZCTF flag before Node starts, without retaining the flag in
# the application process environment.
ENTRYPOINT ["/usr/local/bin/docker-entrypoint.sh"]
CMD ["sh", "-c", "node src/seed.js && exec node server.js"]
