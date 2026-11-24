#!/bin/sh
# Runs only as the initial Linux guest's root. systemd powers off after this unit exits.
set -eu

as_job() {
    /usr/sbin/runuser -u libration-job -g libration-job -- /usr/bin/env -i \
        HOME=/var/lib/libration-job XDG_RUNTIME_DIR=/run/user/1000 \
        DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus DOCKER_CONFIG=/etc/libration/docker-client \
        PATH=/usr/bin:/bin LC_ALL=C "$@"
}

docker() {
    as_job /usr/bin/docker --host unix:///run/user/1000/docker.sock "$@"
}

cleanup() {
    status=$?
    trap - EXIT
    as_job /usr/bin/systemctl --user stop libration-docker.service || :
    /usr/bin/systemctl stop "$user_manager" || :
    exit "$status"
}

test "$(/usr/bin/id -u)" = 0
/usr/bin/udevadm settle --timeout=20
for disk in /dev/vda /dev/vdb /dev/vdc; do
    test -b "$disk"
    test "$(/usr/bin/stat -c '%u:%g:%a' "$disk")" = 0:0:600
done
set -- /sys/class/net/*
test "$*" = /sys/class/net/lo
/usr/sbin/ip link set lo up
job_uid=$(/usr/bin/id -u libration-job)
test "$job_uid" = 1000
user_manager="user@${job_uid}.service"

trap cleanup EXIT
trap 'exit 70' HUP INT TERM
/usr/bin/systemctl start "$user_manager"
as_job /usr/bin/systemctl --user start libration-docker.service
test -S /run/user/1000/docker.sock
test "$(docker container ls -aq)" = ''
docker image load < /opt/libration/seed/workload.tar.gz
docker image load < /opt/libration/seed/postgres.tar.gz

value() {
    /usr/local/bin/python3.14 -I -c 'import json, sys; print(json.load(open("/etc/libration/workload.json"))[sys.argv[1]])' "$1"
}

workload=$(value workload_image)
reference=$(value database_reference)
manifest=$(value database_manifest)
test "$(docker image inspect --platform linux/arm64 --format '{{.Id}}/{{.Os}}/{{.Architecture}}' libration-workload:offline)" = "$workload/linux/arm64"
test "$(docker image inspect --platform linux/arm64 --format '{{.Id}}/{{.Os}}/{{.Architecture}}' "$reference")" = "$manifest/linux/arm64"
case "$reference" in
    pgvector/pgvector:pg18) ;;
    pgvector/pgvector:pg18@sha256:*)
        index=${reference#*@}
        test "$(docker image inspect --format '{{.Id}}' "$reference")" = "$index"
        docker image inspect --format '{{range .RepoDigests}}{{println .}}{{end}}' "$reference" |
            /usr/bin/grep -Fx "pgvector/pgvector@$index" >/dev/null
        ;;
    *) exit 70 ;;
esac

# Prove this exact reference is usable locally. The container is never started.
smoke=$(docker create --pull=never --platform linux/arm64 "$reference")
docker container rm "$smoke" >/dev/null
test "$(docker container ls -aq)" = ''
/usr/local/bin/python3.14 -I /opt/libration/road/runner/guest-workload/supervisor.py run
