#!/bin/sh
# Rebuilds requirements.txt with exact versions from requirements.in.
set -eu
cd "$(dirname "$0")"
docker run --rm -v "$PWD/requirements.in:/r.in:ro" python:3.12-slim sh -ec '
  pip install -q --no-cache-dir torch==2.4.1 --index-url https://download.pytorch.org/whl/cpu >&2
  pip install -q --no-cache-dir -r /r.in >&2
  pip check >&2
  echo "# Made by lock.sh from requirements.in. Do not edit. torch is in the Dockerfile."
  pip freeze | grep -v "^torch=="
' > requirements.txt.new
mv requirements.txt.new requirements.txt
