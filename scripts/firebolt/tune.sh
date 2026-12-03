#!/usr/bin/env bash
# Step "tune" (Firebolt, tuned-design track only; the baseline never runs it): after the load, create the
# aggregating indexes designed for the queries Firebolt lost or that Vertica got live aggregate projections for:
# every sql/firebolt/tuned/*.sql except *_drop.sql, in name order, one statement at a time on $SCHEMA. Firebolt
# builds an aggregating index from the existing rows when it is created; the time of the step is logged and
# saved as tune.info next to load.info (it belongs to the cost of the tuned design).
source "$(dirname "${BASH_SOURCE[0]}")/../common.sh"
t0=$(date +%s.%N)
for f in "$REPO_DIR"/sql/firebolt/tuned/*.sql; do
    [[ "$f" == *_drop.sql ]] && continue
    log "tune: $(basename "$f")"
    python3 -c "
import sys
t = '\n'.join(l for l in open(sys.argv[1]) if not l.lstrip().startswith('--'))
for s in t.split(';'):
    s = ' '.join(s.split())
    if s: print(s)" "$f" | while read -r stmt; do
        fb_sql "$SCHEMA" "$stmt" >/dev/null || die "tune failed in $(basename "$f"): $stmt"
    done
done
secs=$(echo "$(date +%s.%N) - $t0" | bc)
tables=$(fb_sql "$SCHEMA" "select sum(compressed_bytes) from information_schema.tables where table_type = 'BASE TABLE' and table_schema = 'public'")
indexes=$(fb_sql "$SCHEMA" "select coalesce(sum(compressed_bytes), 0) from information_schema.indexes where index_type = 'aggregating'")
mkdir -p "$STATE_DIR"; printf 'tune_seconds=%s\ntuned_storage_bytes=%s\ntuned_index_bytes=%s\n' "$secs" "$((tables + indexes))" "$indexes" > "$STATE_DIR/tune.info"
log "tuned design applied in ${secs}s"
