#!/bin/bash
# mkws.sh <workspace-name> <head-sha> <charge-rev-sha> <slot>: agents' clone at an exact head + guard + env.sh
set -u
S="${SEAT_SCRATCH:?set SEAT_SCRATCH to your scratch folder}"
N="$1"; H="$2"; M="$3"; SLOT="$4"; W="$S/$N"
bash "$S/tools/build_ws.sh" "$W" "$H" "$M" 2>&1 | tail -4
mkdir -p "$W/guard" "$W/inputs" "$W/out" "$W/tmp" || exit 1
sed -e "s#__W__#$W#" -e "s#__SLOT__#$SLOT#g" "$S/tools/guard-docker.template" > "$W/guard/docker" && chmod +x "$W/guard/docker"
cat > "$W/env.sh" <<ENV
export W=$W
export PY=$S/venv314/bin/python
export PY312=$S/venv312/bin/python
export PATH=$W/guard:/opt/homebrew/opt/openssl@3/bin:/usr/bin:/bin:/usr/sbin:/sbin
export TMPDIR=$W/tmp
export PYTHONDONTWRITEBYTECODE=1
export SPINE_TEST_WORKER=$SLOT
export GIT_NO_LAZY_FETCH=1
export DOCKER_HOST=unix://$HOME/.docker/run/docker.sock
ENV
echo "workspace $W slot $SLOT ready"
