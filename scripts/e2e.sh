#!/usr/bin/env bash
# Phase 7: end-to-end run against the real stack with stand-ins for the AI
# model, search model and tool server. Its own Compose project and database.
#
#   scripts/e2e.sh up     # build, start, migrate
#   scripts/e2e.sh test   # run the Playwright scenarios (starts the stack first)
#   scripts/e2e.sh layout # 5.7: widths and labels in Chromium, Firefox, WebKit (Docker image)
#   scripts/e2e.sh stop   # stop the containers; data stays (never `down -v`)
#   scripts/e2e.sh dc ... # any docker compose command for the e2e project
set -euo pipefail
cd "$(dirname "$0")/.."
# E2E_PROJECT: another project name gives a separate database (e.g. a clean CI-like run).
dc() { docker compose -p "${E2E_PROJECT:-runwise-e2e}" --env-file backend/.env -f docker-compose.yml -f docker-compose.e2e.yml "$@"; }

up() {
  dc up -d --build
  dc exec -T web sh -c "python wait_for_db.py && python manage.py migrate --noinput"
  for _ in $(seq 1 90); do
    curl -fs http://localhost:18000/api/health/ >/dev/null && curl -fs -o /dev/null http://localhost:13000/login && return 0
    sleep 2
  done
  echo "The e2e stack did not answer in time." >&2
  return 1
}

case "${1:-test}" in
  up) up ;;
  stop) dc stop ;;
  dc) shift; dc "$@" ;;
  test)
    up
    cd e2e
    [ -d node_modules ] || npm ci
    npx playwright test --project=scenarios "${@:2}"
    ;;
  layout)
    up
    [ -d e2e/node_modules ] || (cd e2e && npm ci)
    # The Playwright image has all three browsers and their system libraries.
    # Run as the caller so test-results stay writable for the host run.
    docker run --rm --network host --user "$(id -u):$(id -g)" -v "$PWD/e2e:/e2e" -w /e2e -e HOME=/tmp \
      "mcr.microsoft.com/playwright:v$(node -p "require('./e2e/node_modules/@playwright/test/package.json').version")-noble" \
      npx playwright test --project=layout-chromium --project=layout-firefox --project=layout-webkit
    ;;
  *) echo "Usage: $0 up|test|layout|stop|dc" >&2; exit 2 ;;
esac
