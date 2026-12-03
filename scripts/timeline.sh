# Timeline of a load or power run, for the charts and the film (sourced by
# load_data.sh and run_queries.sh). Writes into one folder under $TIMELINE_DIR
# (default private/story/scene_data/, git-ignored: nothing of it is published unless chosen):
#   events.tsv   epoch_ms <TAB> event <TAB> details   (start, iteration, query_start, query_end, end, ...)
#   trace.tsv    one line per query: end epoch_ms, ms, run, iteration, query, status
#   samples.tsv  host time series every 0.5 s (scripts/sampler.py: CPU, memory, page cache,
#                major faults, disk bytes, memory and CPU of the database processes)
# The sampler reads /proc only and is the same for both products. TIMELINE=no turns it off.

TIMELINE_DIR=${TIMELINE_DIR:-$REPO_DIR/private/story/scene_data}
TL_DIR=""
TL_PID=""

ms() { date +%s%3N; }

tl_start() {   # $1 folder
    [[ "${TIMELINE:-yes}" == no ]] && return 0
    TL_DIR=$1
    mkdir -p "$TL_DIR"
    : > "$TL_DIR/events.tsv"
    [[ -f "$TL_DIR/trace.tsv" ]] || printf 'end_ms\tms\trun\titeration\tquery\tstatus\n' > "$TL_DIR/trace.tsv"
    if [[ -r /proc/stat ]]; then
        # started from a subshell, so it is not a job of the calling script: a bare
        # "wait" there (load_data.sh waits for its load jobs) must not wait for it
        TL_PID=$( python3 -I "$REPO_DIR/scripts/sampler.py" "$TL_DIR/samples.tsv" --procs "${DB_PROCS:-}" \
                      --fs "$(df --output=target "$WORK_DIR" 2>/dev/null | tail -1),/" \
                      </dev/null >/dev/null 2>&1 & echo $! )
        trap 'tl_stop' EXIT
    fi
    tl_event start "$@"
}

tl_event() {   # $1 event, then details
    [[ -n "$TL_DIR" ]] || return 0
    local e=$1; shift
    printf '%s\t%s\t%s\n' "$(ms)" "$e" "$*" >> "$TL_DIR/events.tsv"
}

tl_trace() {   # $1 t0 (epoch s.ns), $2 t1, $3 run, $4 iteration, $5 query, $6 status
    [[ -n "$TL_DIR" ]] || return 0
    awk -v a="$1" -v b="$2" -v r="$3" -v i="$4" -v q="$5" -v s="$6" \
        'BEGIN { printf "%d\t%d\t%s\t%s\t%s\t%s\n", b * 1000, (b - a) * 1000, r, i, q, s }' >> "$TL_DIR/trace.tsv"
}

tl_stop() {
    [[ -n "$TL_DIR" ]] || return 0
    tl_event end
    if [[ -n "$TL_PID" ]]; then   # not our child: stop it and wait until it is gone (last line flushed)
        kill "$TL_PID" 2>/dev/null || true
        for _ in 1 2 3 4 5 6 7 8 9 10; do kill -0 "$TL_PID" 2>/dev/null || break; sleep 0.2; done
    fi
    TL_PID=""; TL_DIR=""
}
