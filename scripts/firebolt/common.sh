# Firebolt Core: client helpers and the db_* hooks used by the shared steps (the hook
# list is at the top of scripts/vertica/common.sh). Sourced by scripts/common.sh
# when PRODUCT=firebolt.
#
# One Firebolt Core node in Docker (scripts/firebolt/server.sh), queried over its
# HTTP API by scripts/firebolt/fbq.py. Each scale factor is a database named
# $SCHEMA. Result cache off for every query. Subresult cache on (Firebolt's advice for
# benchmarks; with it off q61 fails with "Pipeline stuck"), but cleared before every
# query outside the timed part (db_before_query), so nothing carries over between
# queries or iterations.

PRODUCT_NAME=Firebolt
DB_PROCS=firebolt         # process names for the timeline sampler (scripts/timeline.sh)
PRODUCT_STEPS="schema gen load queries run"

FB_DATA_DIR=${FB_DATA_DIR:-$WORK_DIR/firebolt}
FB_CLIENT=("python3" "-I" "$PRODUCT_DIR/fbq.py" --endpoint "http://127.0.0.1:$FB_PORT")
FB_SETTINGS=(--set enable_result_cache=false)
# FB_QUERY_SETTINGS: further settings for every statement, "key=value key=value" (config.env)
for kv in ${FB_QUERY_SETTINGS:-}; do FB_SETTINGS+=(--set "$kv"); done

# fb_sql <database or ""> <sql>: one statement, rows on stdout
fb_sql() {
    local db=$1; shift
    printf '%s;\n' "$1" | "${FB_CLIENT[@]}" ${db:+--database "$db"} "${FB_SETTINGS[@]}"
}
# single value from a query on $SCHEMA (falls back to no database when it does not exist)
fb_value() { fb_sql "$SCHEMA" "$1" 2>/dev/null || fb_sql "" "$1"; }

# --- load ---------------------------------------------------------------------

db_check_loaded() {
    local rows
    rows=$(fb_sql "$SCHEMA" "select count(*) from store_sales" 2>/dev/null) \
        || die "no data in database $SCHEMA, run: ./tpcds.sh load"
    (( rows > 0 )) || die "store_sales is empty, run: ./tpcds.sh load"
}

# Firebolt Core reads local files with READ_CSV (COPY FROM a local path is not
# supported: "Posix storage API not supported by cloud clients"), and READ_CSV takes
# one URL (a file, or a folder with all files below it). So the files of the table
# are hard-linked into a folder of their own ($DATA_DIR/.by_table/<table>/, no copy),
# and one INSERT ... SELECT reads that folder in parallel and casts each field to
# the column type. The flat files are read as they are (dsdgen -TERMINATE N: no
# delimiter at the end of the line); an empty field is NULL. infer_schema => false:
# every field is read as text and cast only to its column type (with inference, a zip
# code such as 04111 was read as the number 4111 and lost its leading zero).
# Prints the number of rows in the table.
db_copy_table() {
    local t=$1 dir cols
    shift
    dir="$DATA_DIR/.by_table/$t"
    rm -rf "$dir"; mkdir -p "$dir"
    ln -f "$@" "$dir/"
    cols=$(fb_sql "$SCHEMA" "select 'f' || (ordinal_position - 1) || '::' || data_type from information_schema.columns
        where table_schema = 'public' and table_name = '$t' order by ordinal_position" | paste -sd, -) || return 1
    [[ -n "$cols" ]] || return 1
    fb_sql "$SCHEMA" "insert into $t select $cols from read_csv(url => '$dir/', delimiter => '|',
        header => false, empty_field_as_null => true, infer_schema => false)" >/dev/null || return 1
    rm -rf "$dir"
    fb_sql "$SCHEMA" "select count(*) from $t"
}

# the baseline has no further indexes; the aggregating indexes of the tuned track come from ./tpcds.sh tune
db_build_indexes() { :; }

# Firebolt has no ANALYZE: it keeps storage statistics itself
db_collect_statistics() { :; }

db_wait_background() { :; }

db_stored_bytes() {   # compressed size of each table
    fb_sql "$SCHEMA" "select table_name || ',' || compressed_bytes from information_schema.tables
        where table_type = 'BASE TABLE' and table_schema = 'public'"
}

# --- power run ----------------------------------------------------------------

DB_QUERY_CMD=("${FB_CLIENT[@]}" --database "$SCHEMA" "${FB_SETTINGS[@]}")

# called by run_queries.sh before each query, before its clock starts
db_before_query() { fb_sql "$SCHEMA" "clear query cache" >/dev/null; }

db_run_begin() {
    fb_value "select 1" >/dev/null || die "Firebolt is not reachable (scripts/firebolt/server.sh start)"
    fb_sql "$SCHEMA" "clear cache" >/dev/null || log "clear cache failed"
    RUN_START=$(date "+%F %T")
    log "Firebolt $(fb_value 'select version()'), image $FB_IMAGE"
}

# Every query is labelled <run id>_<iteration>_<query> (query_label, in
# information_schema.engine_query_history); the label is the tag of the query.
# The time limit is enforced by run_queries.sh (it stops the client and calls
# db_cancel_query); statement_timeout, a little longer, is a safety net on the server.
db_query_input() {
    local name="${RUN_ID}_${it}_${q#query}"
    echo "$name" > "$2"
    echo "-- fbq: query_label=$name"
    echo "-- fbq: statement_timeout=$(( (${limit%.*} + 10) * 1000 ))"
    cat "$1"
}

db_cancel_query() {
    [[ -s "$1" ]] || return 0
    local id
    for id in $(fb_sql "$SCHEMA" "select query_id from information_schema.engine_running_queries
                                where query_label = '$(head -1 "$1")'" 2>/dev/null); do
        fb_sql "$SCHEMA" "cancel query where query_id = '$id'" >/dev/null 2>&1 || true
    done
}

# Server time, peak memory and spills of every query from the query history:
#   server_times.csv  iteration,query,server_seconds,memory_mb  (sum over the statements)
#   spills.csv        event_type,count,bytes
#   query_history.csv the history rows of the run (label, status, times, rows, bytes)
db_save_run() {
    local result_dir=$1 i
    # proof that nothing left the machine: blocked-connection counters and the logged attempts of this run
    { echo "# firewall rules (packets bytes ...) at the end of the run; logged attempts since $RUN_START"
      "$PRODUCT_DIR/firewall.sh" status
      sudo journalctl -k --since "$RUN_START" --no-pager 2>/dev/null | grep "fbtpcds-out:" || echo "no outgoing connection attempt logged"
    } > "$result_dir/firewall.txt" 2>&1 || true
    sleep 2   # the history row can be written just after the response
    for (( i = 0; i < 2; i++ )); do
        fb_sql "$SCHEMA" "select query_label, status, duration_us, e2e_duration_us, peak_memory_bytes,
                spilled_bytes, scanned_rows, scanned_bytes, returned_rows
            from information_schema.engine_query_history
            where query_label like '${RUN_ID}_%' and status <> 'STARTED_EXECUTION'
            order by submitted_time" > "$result_dir/query_history.raw" && break
        sleep 5
    done
    python3 - "$result_dir" <<'EOF'
import csv, sys
from collections import defaultdict
d = sys.argv[1]
rows = [l.rstrip("\n").split("|") for l in open(f"{d}/query_history.raw") if l.strip()]
with open(f"{d}/query_history.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["query_label", "status", "duration_us", "e2e_duration_us", "peak_memory_bytes",
                "spilled_bytes", "scanned_rows", "scanned_bytes", "returned_rows"])
    w.writerows(rows)
agg = defaultdict(lambda: [0.0, 0])
spill_n = spill_b = 0
for r in rows:
    label, status, dur, e2e, mem, spilled = r[:6]
    it, q = label.rsplit("_", 2)[-2:]
    a = agg[(int(it), q)]
    a[0] += int(dur or 0) / 1e6
    a[1] = max(a[1], int(mem or 0))
    if int(spilled or 0) > 0:
        spill_n += 1; spill_b += int(spilled)
with open(f"{d}/server_times.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["iteration", "query", "server_seconds", "memory_mb"])
    for (it, q), (s, m) in sorted(agg.items()):
        w.writerow([it, q, f"{s:.3f}", round(m / 2**20)])
with open(f"{d}/spills.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["event_type", "count", "bytes"])
    w.writerow(["QUERIES_SPILLED", spill_n, spill_b])
EOF
    rm -f "$result_dir/query_history.raw"
}

# A query that Firebolt stops because spilling would leave too little free disk
# ("Cannot proceed with spilling", spill_space_ratio_threshold) did not finish: it is
# reported like a time-out and not run again in the later iterations.
db_error_is_unfinished() { grep -q "Cannot proceed with spilling" "$1" 2>/dev/null; }

db_run_end() { :; }

# --- environment --------------------------------------------------------------

db_data_path() { echo "$FB_DATA_DIR"; }

db_env_rows() {
    local version tables
    version=$(fb_value "select version()" 2>/dev/null | head -1 || true)
    tables=$(fb_sql "$SCHEMA" "select count(*) || ' tables, primary indexes: ' || string_agg(table_name || '(' || primary_index || ')', ' ')
        from information_schema.tables where table_type = 'BASE TABLE' and table_schema = 'public'" 2>/dev/null | head -1 || true)
    cat <<EOF
| Database | $PRODUCT_NAME |
| Version | ${version:-n/a} |
| Deployment | Firebolt Core, 1 node, Docker image $FB_IMAGE |
| Engine settings | sql/firebolt/config.yaml (max_server_memory_usage 40GiB, telemetry off); result cache off; subresult cache on, cleared (CLEAR QUERY CACHE) before every query, outside the timed part; further settings: ${FB_QUERY_SETTINGS:-none} |
| Network | telemetry off in the configuration; outgoing traffic of the container blocked by a host firewall rule during the runs (firewall.txt) |
| Tables | ${tables:-n/a} |
EOF
}
