FROM node:20-slim AS deps
WORKDIR /app
COPY package.json package-lock.json* ./
RUN npm ci --no-audit --no-fund || npm install --no-audit --no-fund

FROM node:20-slim AS builder
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY . .
RUN npm run build

FROM node:20-slim AS runner
WORKDIR /app
ENV NODE_ENV=production
ENV PORT=3000
ENV HOSTNAME=0.0.0.0
RUN groupadd --system --gid 10001 challenge \
    && useradd --system --uid 10001 --gid challenge --home-dir /nonexistent --shell /usr/sbin/nologin challenge
COPY --from=builder /app/public ./public
COPY --from=builder /app/.next/standalone ./
COPY --from=builder /app/.next/static ./.next/static
COPY docker-entrypoint.sh ./docker-entrypoint.sh
RUN chown -R root:root /app \
    && chmod -R 0555 /app \
    && chmod 0555 ./docker-entrypoint.sh
USER 10001:10001
EXPOSE 3000
ENTRYPOINT ["./docker-entrypoint.sh"]
