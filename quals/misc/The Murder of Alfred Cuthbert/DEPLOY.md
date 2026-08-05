# The Murder of Alfred Cuthbert - Oracle Deployment

## Model deployment

This challenge uses a static answer and a network oracle:

- TCP port: `1337`
- Protocol: TCP
- Flag in GZCTF: `ITFEST26{Oliver_Allion}`
- Dynamic flag environment: not used
- Player attachment: none

Do not publish `README.md`, `DEPLOY.md`, or the server source as a player
attachment. `README.md` contains the organizer's flag.

## Local validation

```bash
docker compose build
docker compose up -d
nc 127.0.0.1 31337
docker compose down
```

Each connection receives a fresh `main.py` process. A session is terminated
after five minutes.

## Publish to GHCR

Run from the root of the `micro2026` repository after placing this directory at
`quals/misc/the-murder-of-alfred-cuthbert/server`:

```bash
COMMIT_SHA="$(git rev-parse HEAD)"
IMAGE_TAG="sha-${COMMIT_SHA}"
IMAGE="ghcr.io/cybersecurityipb/micro2026-alfred-cuthbert"

docker buildx build \
  --platform linux/amd64 \
  --pull \
  --label "org.opencontainers.image.source=https://github.com/cybersecurityipb/micro2026" \
  --label "org.opencontainers.image.revision=${COMMIT_SHA}" \
  -t "${IMAGE}:${IMAGE_TAG}" \
  -t "${IMAGE}:latest" \
  --push \
  quals/misc/the-murder-of-alfred-cuthbert/server

echo "${IMAGE}:${IMAGE_TAG}"
```

On the challenge VPS:

```bash
IMAGE_TAG='sha-REPLACE_WITH_COMMIT_SHA'
k3s crictl pull \
  "ghcr.io/cybersecurityipb/micro2026-alfred-cuthbert:${IMAGE_TAG}"
```

## GZCTF settings

Create the challenge as a dynamic container, but use a normal static flag:

- Image: `ghcr.io/cybersecurityipb/micro2026-alfred-cuthbert:sha-...`
- Exposed port: `1337`
- Protocol: TCP
- CPU: `0.50`
- Memory: `128 MiB`
- Storage: minimal/default
- Flag: `ITFEST26{Oliver_Allion}`
- Flag type: static/exact
- Flag template (`[GUID]` or `[TEAM_HASH]`): none
- Environment variable `GZCTF_FLAG`: not required

Destroy an existing instance after changing the image tag, then create a new
instance so GZCTF starts a Pod from the new image.
