#!/usr/bin/env bash
# The tuned tracks at one scale factor, on the databases loaded by scripts/run_comparison.sh
# (Vertica schema / Firebolt database tpcds_sf$SCALE; the flat files are not needed):
#
#   SCALE=100 scripts/run_tuned.sh
#
#  1. Vertica: start, tuned design (./tpcds.sh tune: projections and live aggregate projections,
#     sql/vertica/tuned/*.sql; designs of an earlier tune are dropped first), empty the OS page cache,
#     power run with the generated queries (RUN_LABEL trackA_projections); the rewritten queries
#     (TUNED=yes, sql/vertica/tuned/queries/), empty the page cache, power run (trackB_tuned_queries);
#     stop. The tuned projections stay in the schema (remove them with the *_drop.sql files).
#  2. Firebolt: start (Docker), aggregating indexes (./tpcds.sh tune, sql/firebolt/tuned/), empty the
#     page cache, power run with the generated queries (trackA_aggidx); the same rewritten queries as
#     Vertica in Firebolt syntax (TUNED=yes, sql/firebolt/tuned/queries/), empty the page cache, power
#     run (trackB_tuned_queries); stop.
#  Firebolt's rewritten queries: the same 11 rewrites as Vertica's (each a port of the file of the same name
#  in sql/vertica/tuned/queries/), plus 4 rewrites of the queries Firebolt loses (16, 38, 50, 85).
# Same time limit per query as the baseline chain (COMPARISON_QUERY_TIMEOUT, default 900 s); every
# step has a time limit. ONLY=vertica|firebolt runs one product. Needs sudo (page cache, Docker).
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"

ONLY=${ONLY:-}
export SCALE SCHEMA="tpcds_sf$SCALE"
export QUERY_TIMEOUT=${COMPARISON_QUERY_TIMEOUT:-900} QUERY_BUDGETS=
T="$REPO_DIR/tpcds.sh"

drop_cache() { sync; echo 3 | sudo tee /proc/sys/vm/drop_caches >/dev/null; }
step() {
    local secs=$1 rc=0; shift
    timeout -k 60 "$secs" "$@" || rc=$?
    (( rc == 124 || rc == 137 )) && die "step over its time limit of ${secs}s: $*"
    (( rc == 0 )) || die "step failed (exit $rc): $*"
}
# drop the tuned design of an earlier tune (the *_drop.sql files), so tune builds it from scratch
untune_vertica() {
    local f
    for f in "$REPO_DIR"/sql/vertica/tuned/*_drop.sql; do
        sed "s/@SCHEMA@/$SCHEMA/g" "$f" | vsql -q -v ON_ERROR_STOP=1 >/dev/null || return 1
    done
}
untune_firebolt() {
    local s
    grep -v '^ *--' "$REPO_DIR/sql/firebolt/tuned/agg_indexes_drop.sql" | tr '\n' ' ' | tr ';' '\n' |
        while read -r s; do if [[ -n "${s// }" ]]; then fb_sql "$SCHEMA" "$s" >/dev/null || exit 1; fi; done
}
export -f untune_vertica untune_firebolt
S=$SCALE
run_limit=$(( 3600 + 60 * S * ITERATIONS ))

log "SF$SCALE tuned tracks: $ITERATIONS iterations, time limit ${QUERY_TIMEOUT}s per query"
if [[ -z "$ONLY" || "$ONLY" == vertica ]]; then
    log "=== Vertica SF$SCALE, tuned design"
    timeout 300 env PRODUCT=firebolt "$REPO_DIR/scripts/firebolt/server.sh" stop 2>/dev/null || true
    step 900 env PRODUCT=vertica "$REPO_DIR/scripts/vertica/server.sh" start
    step 600 env PRODUCT=vertica bash -c "source '$REPO_DIR/scripts/common.sh'; untune_vertica"
    step $(( 1800 + 30 * S )) env PRODUCT=vertica "$T" tune
    step 900 env PRODUCT=vertica "$T" queries
    drop_cache
    step "$run_limit" env PRODUCT=vertica RUN_LABEL=trackA_projections "$T" run
    log "=== Vertica SF$SCALE, tuned design + rewritten queries"
    step 900 env PRODUCT=vertica TUNED=yes "$T" queries
    drop_cache
    step "$run_limit" env PRODUCT=vertica TUNED=yes RUN_LABEL=trackB_tuned_queries "$T" run
    step 900 env PRODUCT=vertica "$REPO_DIR/scripts/vertica/server.sh" stop
fi
if [[ -z "$ONLY" || "$ONLY" == firebolt ]]; then
    log "=== Firebolt SF$SCALE, tuned design"
    timeout 900 env PRODUCT=vertica "$REPO_DIR/scripts/vertica/server.sh" stop 2>/dev/null || true
    step 300 env PRODUCT=firebolt "$REPO_DIR/scripts/firebolt/server.sh" start
    step 300 env PRODUCT=firebolt bash -c "source '$REPO_DIR/scripts/common.sh'; untune_firebolt"
    step $(( 900 + 10 * S )) env PRODUCT=firebolt "$T" tune
    step 900 env PRODUCT=firebolt "$T" queries
    drop_cache
    step "$run_limit" env PRODUCT=firebolt RUN_LABEL=trackA_aggidx "$T" run
    log "=== Firebolt SF$SCALE, tuned design + rewritten queries"
    step 900 env PRODUCT=firebolt TUNED=yes "$T" queries
    drop_cache
    step "$run_limit" env PRODUCT=firebolt TUNED=yes RUN_LABEL=trackB_tuned_queries "$T" run
    step 300 env PRODUCT=firebolt "$REPO_DIR/scripts/firebolt/server.sh" stop
fi
log "=== SF$SCALE tuned tracks done"
