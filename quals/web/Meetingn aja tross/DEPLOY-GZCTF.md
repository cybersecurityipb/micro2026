# Meeting aja tross / Shadow Office — GZCTF Dynamic Container

## GZCTF challenge settings

- Type: `Dynamic Container`
- Category: `Web`
- Container expose port: `3000`
- CPU count: `5` (500m)
- Memory limit: `512 MiB`
- Storage limit: `256 MiB`
- Network mode: `Isolated`
- Traffic capture: off unless explicitly needed
- Suggested flag template:
  `ITFest26{busin3ss_l0g1c_b34ts_jwt_4lg0_every_t1me_[TEAM_HASH]}`

GZCTF injects the generated value as `GZCTF_FLAG`. The entrypoint requires
that variable, writes it to `/tmp/.shadow-office-flag` with mode 0600, removes
`GZCTF_FLAG` from the Node process environment, and generates a fresh random
JWT secret for every container.

## Build and push from the repository root

```bash
cd /opt/micro2026

COMMIT_SHA="$(git rev-parse HEAD)"
IMAGE_TAG="sha-${COMMIT_SHA}"
IMAGE="ghcr.io/valenyanto/micro2026-shadow-office:${IMAGE_TAG}"

docker buildx build \
  --platform linux/amd64 \
  --pull \
  --label 'org.opencontainers.image.source=https://github.com/cybersecurityipb/micro2026' \
  --label "org.opencontainers.image.revision=${COMMIT_SHA}" \
  --tag "${IMAGE}" \
  --push \
  'quals/web/Meeting aja tross/'

docker buildx imagetools inspect "${IMAGE}"
```

Use the immutable `sha-...` tag in GZCTF, not `latest`.

## Mandatory post-build security check

```bash
docker pull "${IMAGE}"
docker run -d --name shadow-office-check \
  --read-only \
  --tmpfs /tmp:size=32m,mode=1777 \
  --tmpfs /app/data:size=8m,mode=1777,uid=10001,gid=10001 \
  --cap-drop ALL \
  --security-opt no-new-privileges:true \
  -e 'GZCTF_FLAG=ITFest26{post_build_TestTeamHash}' \
  "${IMAGE}"

docker inspect shadow-office-check \
  --format 'user={{.Config.User}} entrypoint={{json .Config.Entrypoint}}'

docker exec shadow-office-check sh -lc '
  test "$(id -u):$(id -g)" = "10001:10001"
  test "$(stat -c "%u:%g:%a" /tmp/.shadow-office-flag)" = "10001:10001:600"
  ! tr "\0" "\n" </proc/1/environ | grep -Eq "^(GZCTF_FLAG|FLAG)="
  grep -q "^NoNewPrivs:[[:space:]]*1$" /proc/1/status
'

docker rm -f shadow-office-check
```

## Local Docker smoke test

```bash
cd 'quals/web/Meeting aja tross'

export GZCTF_FLAG='ITFest26{local_dynamic_TestTeamHash}'
docker compose config
docker compose up -d --build
docker compose ps
python3 solver/solve.py http://127.0.0.1:1337
docker compose down
```

The solver must return exactly the dummy value supplied through
`GZCTF_FLAG`. A container started without `GZCTF_FLAG` must exit.

## VPS Challenge pull test

```bash
IMAGE='ghcr.io/valenyanto/micro2026-shadow-office:sha-REPLACE_ME'
k3s crictl pull "${IMAGE}"
k3s crictl images | grep 'micro2026-shadow-office'
```

After changing the image tag in GZCTF, destroy the old instance and create a
new one because the custom Kubernetes manager uses `ImagePullPolicy: Always`.
