#!/usr/bin/env bash
# Both products at one scale factor, in the order of this benchmark:
#
#   SCALE=10 scripts/run_comparison.sh
#
#  1. OS settings (tune_os.sh apply), flat files of SF$SCALE (unless already there)
#  2. Vertica: start, empty the OS page cache, projection design (the committed design
#     file is used when it matches the Vertica version), schema with the designed
#     projections, load, queries, power run; stop
#  3. Firebolt: start (Docker), empty the OS page cache, schema, load, queries, power
#     run (caches cleared at its start, result and subresult cache off); stop
# Only one database runs at a time. Vertica schema / Firebolt database: tpcds_sf$SCALE.
# Both products get the same time limit per query (COMPARISON_QUERY_TIMEOUT, default 900 s).
# DELETE_DATA=yes removes the flat files after the Firebolt load.
# ONLY=vertica|firebolt runs one product only (e.g. to continue an interrupted chain).
# Needs sudo (OS settings, page cache, Docker).
#
# Nothing runs without a time limit: every query has one, and every step below has
# one, generous for the scale factor (step); a step over its limit stops the chain.
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"

DELETE_DATA=${DELETE_DATA:-no}
ONLY=${ONLY:-}
export SCALE SCHEMA="tpcds_sf$SCALE"
# the same flat limit for both products; config.env sets QUERY_TIMEOUT for single runs,
# so the comparison has its own setting (it was silently 3600 s here before)
export QUERY_TIMEOUT=${COMPARISON_QUERY_TIMEOUT:-900} QUERY_BUDGETS=
T="$REPO_DIR/tpcds.sh"
RESULTS="${RESULTS_DIR:-$REPO_DIR/results}"

drop_cache() { sync; echo 3 | sudo tee /proc/sys/vm/drop_caches >/dev/null; }
# step <seconds> <command...>: run with a time limit, stop the chain when it fails or runs over
step() {
    local secs=$1 rc=0; shift
    timeout -k 60 "$secs" "$@" || rc=$?
    (( rc == 124 || rc == 137 )) && die "step over its time limit of ${secs}s: $*"
    (( rc == 0 )) || die "step failed (exit $rc): $*"
}
S=$SCALE
# whole power run: 99 queries x ITERATIONS, each at most QUERY_TIMEOUT; cap = 1 h + 60 s x SF x iterations
# (a backstop only: SF100 x 3 = 6 h, room for a dozen 900 s time-outs per iteration)
run_limit=$(( 3600 + 60 * S * ITERATIONS ))

log "SF$SCALE: $ITERATIONS iterations, time limit ${QUERY_TIMEOUT}s per query for both products"
step 120 sudo "$REPO_DIR/scripts/tune_os.sh" apply >&2
grep -qv performance /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor && die "CPU governor is not performance"
[[ -x "$KIT_DIR/tools/dsdgen" ]] || step 1800 "$T" build
[[ -f "$DATA_DIR/generate.info" ]] || step $(( 900 + 30 * S )) env PRODUCT=vertica "$T" gen

if [[ -z "$ONLY" || "$ONLY" == vertica ]]; then
    log "=== Vertica SF$SCALE"
    timeout 300 env PRODUCT=firebolt "$REPO_DIR/scripts/firebolt/server.sh" stop 2>/dev/null || true
    step 900 env PRODUCT=vertica "$REPO_DIR/scripts/vertica/server.sh" start
    drop_cache
    step 7200 env PRODUCT=vertica "$T" design
    step $(( 1800 + 60 * S )) env PRODUCT=vertica "$T" schema load
    step 900 env PRODUCT=vertica "$T" queries
    drop_cache
    step "$run_limit" env PRODUCT=vertica "$T" run
    step 900 env PRODUCT=vertica "$REPO_DIR/scripts/vertica/server.sh" stop
fi

if [[ -z "$ONLY" || "$ONLY" == firebolt ]]; then
    log "=== Firebolt SF$SCALE"
    timeout 900 env PRODUCT=vertica "$REPO_DIR/scripts/vertica/server.sh" stop 2>/dev/null || true
    step 300 env PRODUCT=firebolt "$REPO_DIR/scripts/firebolt/server.sh" start
    drop_cache
    step $(( 1800 + 120 * S )) env PRODUCT=firebolt "$T" schema load
    step 900 env PRODUCT=firebolt "$T" queries
    [[ "$DELETE_DATA" == yes ]] && { log "removing the flat files in $DATA_DIR"; rm -rf "$DATA_DIR"; }
    drop_cache
    step "$run_limit" env PRODUCT=firebolt "$T" run
    step 300 env PRODUCT=firebolt "$REPO_DIR/scripts/firebolt/server.sh" stop
fi
log "=== SF$SCALE done"
