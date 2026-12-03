#!/usr/bin/env bash
set -euo pipefail

USERS="${TEACHER_ACCOUNT:-decima} $(seq -f "etu%g" -s " " 1 "${STUDENT_COUNT:-15}")"
TOKEN="${PLAYGROUND_TOKEN:-}"

mkdir -p /notebooks

for user in $USERS; do
  mkdir -p "/notebooks/${user}"
  for tpl in /opt/templates/*.ipynb /opt/templates/*.csv; do
    [ -e "$tpl" ] || continue
    base="$(basename "$tpl")"
    if [ ! -f "/notebooks/${user}/${base}" ]; then
      sed "s/CREATE DATABASE etuN/CREATE DATABASE ${user}/" "$tpl" > "/notebooks/${user}/${base}"
    fi
  done
  for connector in /opt/connectors/*/; do
    project="/notebooks/${user}/$(basename "$connector")"
    mkdir -p "$project"
    tar -C "$connector" --exclude=./node_modules -cf - . | tar -C "$project" --skip-old-files -xf -
  done
done

exec jupyter lab \
  --ip=0.0.0.0 \
  --port=8888 \
  --no-browser \
  --allow-root \
  --ServerApp.root_dir=/notebooks \
  --ServerApp.allow_origin='*' \
  --ServerApp.trust_xheaders=True \
  --ServerApp.allow_remote_access=True \
  --IdentityProvider.token="${TOKEN}"
