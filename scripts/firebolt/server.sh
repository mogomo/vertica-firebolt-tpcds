#!/usr/bin/env bash
# Start / stop Firebolt Core (one node) in Docker.
#
#   scripts/firebolt/server.sh start|stop|status
#
# The image is pinned by digest (FB_IMAGE). Data: $FB_DATA_DIR (bind mount of
# /var/lib/firebolt); engine settings: sql/firebolt/config.yaml; the flat files of
# $WORK_DIR/data are mounted read-only at the same path, so COPY reads them where
# they are. HTTP on 127.0.0.1:$FB_PORT only. Telemetry off (config + DO_NOT_TRACK),
# and the container's outgoing traffic is blocked while it runs (firewall.sh: on
# before the container starts, off after it is removed).
# Docker itself is started here and stopped again on "stop", so it does not run
# while Vertica is measured.
source "$(dirname "${BASH_SOURCE[0]}")/../common.sh"

case "${1:-status}" in
    start)
        fb_value "select 1" >/dev/null 2>&1 && exit 0
        sudo systemctl start docker
        "$(dirname "${BASH_SOURCE[0]}")/firewall.sh" on >&2
        mkdir -p "$FB_DATA_DIR" "$WORK_DIR/data"
        sudo chown 3473:3473 "$FB_DATA_DIR"
        sudo cp "$REPO_DIR/sql/firebolt/config.yaml" "$FB_DATA_DIR/config.yaml"
        sudo chown 3473:3473 "$FB_DATA_DIR/config.yaml"
        sudo docker rm -f "$FB_CONTAINER" >/dev/null 2>&1 || true
        sudo docker run -d --name "$FB_CONTAINER" \
            --ulimit memlock=8589934592:8589934592 --security-opt seccomp=unconfined \
            -e DO_NOT_TRACK=1 -e SCARF_NO_ANALYTICS=1 \
            -p "127.0.0.1:$FB_PORT:3473" \
            -v "$FB_DATA_DIR:/var/lib/firebolt" \
            -v "$WORK_DIR/data:$WORK_DIR/data:ro" \
            "$FB_IMAGE" >/dev/null
        for (( i = 0; i < 120; i++ )); do
            fb_value "select 1" >/dev/null 2>&1 && { log "Firebolt Core is up ($(fb_value 'select version()'))"; exit 0; }
            sleep 1
        done
        sudo docker logs --tail 30 "$FB_CONTAINER" >&2
        die "Firebolt Core did not start" ;;
    stop)
        sudo docker stop -t 120 "$FB_CONTAINER" >/dev/null 2>&1 || true
        sudo docker rm "$FB_CONTAINER" >/dev/null 2>&1 || true
        "$(dirname "${BASH_SOURCE[0]}")/firewall.sh" off >&2 || true
        sudo systemctl stop docker docker.socket ;;
    status)
        sudo docker ps -a --filter "name=^$FB_CONTAINER\$" --format '{{.Names}} {{.Status}} {{.Image}}' 2>/dev/null ;;
    *)  sed -n '2,4p' "$0" | sed 's/^# \{0,1\}//'; exit 1 ;;
esac
