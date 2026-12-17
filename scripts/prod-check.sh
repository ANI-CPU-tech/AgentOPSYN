#!/usr/bin/env bash
# 6.5: run docker-compose.prod.yml locally behind HTTPS (Caddy) and check it.
# Its own Compose project, database and settings file (e2e/.prod.env).
#
#   scripts/prod-check.sh up     # make settings once, build, start, migrate
#   scripts/prod-check.sh test   # up, then the HTTPS checks and the browser check
#   scripts/prod-check.sh stop   # stop the containers; data stays (never `down -v`)
#   scripts/prod-check.sh dc ... # any docker compose command for this project
set -euo pipefail
cd "$(dirname "$0")/.."
SITE=https://localhost:18443
ENV_FILE=e2e/.prod.env
dc() { docker compose -p runwise-prod --env-file "$ENV_FILE" -f docker-compose.prod.yml -f docker-compose.https.yml "$@"; }

settings() {
  # Made once: the database keeps the first password.
  [ -f "$ENV_FILE" ] && return 0
  python3 - "$ENV_FILE" "$SITE" <<'PY'
import base64, os, re, secrets, sys
path, site = sys.argv[1], sys.argv[2]
text = open("backend/.env.example").read()
values = {
    "SECRET_KEY": secrets.token_urlsafe(50),
    "FERNET_KEY": base64.urlsafe_b64encode(os.urandom(32)).decode(),
    "DB_PASSWORD": secrets.token_urlsafe(16),
    "DEBUG": "False",
    "ALLOWED_HOSTS": "localhost",
    "NUM_PROXIES": "1",
    "FRONTEND_URL": site,
    "BACKEND_URL": site,
    "PUBLIC_API_URL": f"{site}/api",
    "CORS_ALLOWED_ORIGINS": site,
}
for key, value in values.items():
    text = re.sub(rf"^{key}=.*$", f"{key}={value}", text, flags=re.M)
fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
os.write(fd, text.encode())
os.close(fd)
PY
}

up() {
  settings
  dc up -d --build
  dc exec -T web sh -c "python wait_for_db.py && python manage.py migrate --noinput"
  for _ in $(seq 1 90); do
    curl -kfs "$SITE/api/health/" >/dev/null && curl -kfs -o /dev/null "$SITE/login" && return 0
    sleep 2
  done
  echo "The production stack did not answer in time." >&2
  return 1
}

check() {
  local fail=0
  expect() { if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; fail=1; fi; }
  expect "ready check passes over https" "curl -kfs $SITE/api/ready/ >/dev/null"
  expect "https answers send HSTS" "curl -ksI $SITE/api/auth/me/ | grep -qi '^strict-transport-security: max-age=31536000'"
  expect "API needs sign-in" "[ \"\$(curl -ks -o /dev/null -w '%{http_code}' $SITE/api/auth/me/)\" = 401 ]"
  # Without the proxy's https header, Django sends people to https.
  expect "plain http is sent to https" "dc exec -T web python -c \"
import http.client
c = http.client.HTTPConnection('127.0.0.1', 8000)
c.request('GET', '/api/auth/me/', headers={'Host': 'localhost'})
r = c.getresponse()
assert r.status == 301 and r.getheader('Location', '').startswith('https://'), (r.status, r.getheader('Location'))
\""
  expect "DEBUG is off" "dc exec -T web python manage.py shell -c 'from django.conf import settings; assert not settings.DEBUG'"
  expect "unknown host refused" "dc exec -T web python -c \"
import http.client
c = http.client.HTTPConnection('127.0.0.1', 8000)
c.request('GET', '/api/auth/me/', headers={'Host': 'evil.test', 'X-Forwarded-Proto': 'https'})
assert c.getresponse().status == 400
\""
  return $fail
}

case "${1:-test}" in
  up) up ;;
  stop) dc stop ;;
  dc) shift; dc "$@" ;;
  test)
    up
    check
    cd e2e
    [ -d node_modules ] || npm ci
    E2E_SITE="$SITE" npx playwright test --project=prod "${@:2}"
    ;;
  *) echo "Usage: $0 up|test|stop|dc" >&2; exit 2 ;;
esac
