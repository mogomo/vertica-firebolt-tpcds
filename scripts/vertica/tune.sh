#!/usr/bin/env bash
# Step "tune" (Vertica, tuned track only; the baseline never runs it): after the load, add the projections and
# live aggregate projections designed from the qprof profiles of the queries Vertica lost:
# every sql/vertica/tuned/*.sql except *_drop.sql, in name order (@SCHEMA@ = $SCHEMA). Each file creates its
# projections, refreshes them from the loaded tables and, where it says so, collects statistics. The time of the
# step is logged and saved as tune.info next to load.info (it belongs to the cost of the tuned design).
source "$(dirname "${BASH_SOURCE[0]}")/../common.sh"
t0=$(date +%s.%N)
for f in "$REPO_DIR"/sql/vertica/tuned/*.sql; do
    [[ "$f" == *_drop.sql ]] && continue
    log "tune: $(basename "$f")"
    out=$(sed "s/@SCHEMA@/$SCHEMA/g" "$f" | vsql -q -v ON_ERROR_STOP=1 -o /dev/null 2>&1) || die "tune failed in $(basename "$f"): $out"
    grep -v "WARNING 4468\|buddy projections" <<< "$out" >&2 || true   # the warning is expected before the refresh
done
secs=$(echo "$(date +%s.%N) - $t0" | bc)
bytes=$(vsql_value "select sum(used_bytes) from v_monitor.projection_storage where anchor_table_schema = '$SCHEMA'")
mkdir -p "$STATE_DIR"; printf 'tune_seconds=%s\ntuned_storage_bytes=%s\n' "$secs" "$bytes" > "$STATE_DIR/tune.info"
log "tuned design applied in ${secs}s: $(vsql_value "select count(*) from v_catalog.projections where projection_schema = '$SCHEMA' and (projection_name ilike '%\_t\_%' or projection_name ilike '%lap%')") tuned projections"
