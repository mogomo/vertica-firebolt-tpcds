#!/usr/bin/env bash
# Step "queries": generate the 99 TPC-DS queries with dsqgen in the product's dialect
# (sql/<product>/dialect.tpl), then apply the product's syntax adjustments
# (scripts/<product>/rewrite.py, when present).
#
# -QUALIFY Y uses the fixed qualification parameters of the specification, so
# every run (and every product) executes exactly the same SQL.
# TUNED=yes (rewritten-queries track only, both products): a query with a hand-rewritten version in
# sql/<product>/tuned/queries/queryNN.sql (or, when its generated text depends on the scale factor,
# sql/<product>/tuned/queries/sf<N>/queryNN.sql) runs that version instead (same answer; the baseline
# never does this).
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"

DSQGEN="$KIT_DIR/tools/dsqgen"
[[ -x "$DSQGEN" ]] || die "dsqgen not built yet, run: ./tpcds.sh build"
[[ -f "$KIT_DIR/query_templates/$PRODUCT.tpl" ]] || die "no dialect $PRODUCT.tpl in the toolkit, run: ./tpcds.sh build"
REWRITE="$PRODUCT_DIR/rewrite.py"

mkdir -p "$QUERY_DIR"
rm -f "$QUERY_DIR"/query*.sql
tmp=$(mktemp -d)
adjusted=()
tuned_list=()
TUNED_QUERY_DIR="$REPO_DIR/sql/$PRODUCT/tuned/queries"
cd "$KIT_DIR/tools"   # dsqgen reads tpcds.idx from its working directory
for (( q = 1; q <= 99; q++ )); do
    "$DSQGEN" -DIRECTORY ../query_templates -TEMPLATE "query$q.tpl" -DIALECT "$PRODUCT" \
        -QUALIFY Y -SCALE "$SCALE" -OUTPUT_DIR "$tmp" -QUIET Y >"$tmp/dsqgen.log" 2>&1 \
        || { cat "$tmp/dsqgen.log" >&2; die "dsqgen failed for query $q"; }
    out=$(printf '%s/query%02d.sql' "$QUERY_DIR" "$q")
    tuned=$(printf '%s/query%02d.sql' "$TUNED_QUERY_DIR" "$q")
    tuned_sf=$(printf '%s/sf%s/query%02d.sql' "$TUNED_QUERY_DIR" "$SCALE" "$q")
    if [[ "${TUNED:-no}" == yes && -f "$tuned_sf" ]]; then
        # tuned track, a query whose generated text depends on the scale factor: rewritten per scale factor
        cp "$tuned_sf" "$out"; tuned_list+=("$q")
    elif [[ "${TUNED:-no}" == yes && -f "$tuned" ]]; then
        # tuned track: the query rewritten by hand (same answer, see its header); only for queries whose
        # generated text is the same at every scale factor (the check below stops otherwise)
        grep -q "^-- generated text: same at every scale factor" "$tuned" || die "$tuned: not marked as scale-independent"
        cp "$tuned" "$out"; tuned_list+=("$q")
    elif [[ -f "$REWRITE" ]]; then
        python3 "$REWRITE" < "$tmp/query_0.sql" > "$out"
        cmp -s "$tmp/query_0.sql" "$out" || adjusted+=("$q")
    else
        cp "$tmp/query_0.sql" "$out"
    fi
    rm -f "$tmp/query_0.sql"
done
rm -rf "$tmp"
[[ -f "$REWRITE" ]] && log "syntax adjusted for $PRODUCT_NAME: queries ${adjusted[*]:-none}"
[[ "${TUNED:-no}" == yes ]] && log "TUNED=yes: queries rewritten by hand (sql/$PRODUCT/tuned/queries): ${tuned_list[*]:-none}"
log "generated $(ls "$QUERY_DIR"/query*.sql | wc -l) queries in $QUERY_DIR"
