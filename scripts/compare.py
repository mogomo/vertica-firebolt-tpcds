#!/usr/bin/env python3
"""Step "compare": side-by-side table of several results folders -> COMPARISON.md.

Usage: compare.py results/<run-a> results/<run-b> ... [-o COMPARISON.md]

Reads metrics.csv and timings.csv of every folder (written by report.py). The
columns are the runs, named after their product and scale factor; the key
metrics come first, then the best time of every query in each run. Bar charts
(SVG) go to charts/ next to the output file. Standard library only.

A query that did not finish within its time limit counts with its limit; totals
that contain one are lower bounds, shown as ">= x", and the query as "> limit".
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import charts  # noqa: E402

KEY_METRICS = [                # metric, label, format
    ("product_version", "Version", "{}"),
    ("deployment", "Deployment", "{}"),
    ("scale_factor", "Scale factor", "{}"),
    ("raw_data_bytes", "Flat files", "gb"),
    ("stored_bytes", "Stored in the database after the load (all copies / indexes)", "gb"),
    ("compression_ratio", "Compression (raw / stored)", "{}x"),
    ("stored_bytes_without_indexes", "Stored without indexes", "gb"),
    ("compression_ratio_without_indexes", "Compression without indexes", "{}x"),
    ("load_seconds", "Load time (COPY)", "s1"),
    ("load_throughput", "Load throughput", "{} MB/s"),
    ("index_seconds", "Primary keys and indexes", "s1"),
    ("stats_seconds", "Statistics", "s1"),
    ("tune_seconds", "Tuned design: build time (./tpcds.sh tune)", "s1"),
    ("tuned_stored_bytes", "Tuned design: stored in the database with it", "gb"),
    ("queries_ok_all_iterations", "Queries OK in all iterations", "{}/99"),
    ("queries_not_finished", "Queries not finished within the limit", "{}"),
    ("power_best_iteration_seconds", "Power run, best iteration", "{} s"),
    ("power_sum_best_per_query_seconds", "Sum of the best time of each query", "{} s"),
    ("geomean_best_per_query_seconds", "Geometric mean of the best times", "{} s"),
    ("queries_under_1s_best", "Queries under 1 s", "{}"),
    ("max_query_memory_acquired_mb", "Largest memory of one query", "mb"),
    ("spill_events_per_iteration", "Spills per iteration (Vertica events / Firebolt queries that spilled)", "{}"),
    ("spill_bytes_per_iteration", "Temporary file bytes per iteration", "gb"),
    ("iterations", "Iterations", "{}"),
]


LOWER_BOUND = {   # metric -> flag metric that marks it as a lower bound
    "power_best_iteration_seconds": "power_best_iteration_is_lower_bound",
    "power_sum_best_per_query_seconds": "best_per_query_is_lower_bound",
    "geomean_best_per_query_seconds": "best_per_query_is_lower_bound",
}


def fmt(value, f):
    if value in (None, ""):
        return "-"
    if f == "gb":
        return f"{int(value) / 1e9:.1f} GB"
    if f == "s1":
        return "-" if float(value) < 0.05 else f"{float(value):.1f} s"
    if f == "mb":
        return f"{float(value) / 1024:.1f} GiB"
    return f.format(value)


TRACKS = [("", "baseline", "Baseline"), ("trackA", "tuned design", "Tuned design"),   # label prefix, series name,
          ("trackB", "tuned queries", "Tuned design + rewritten queries")]          # chart group; in order


def track_of(folder):
    """Track index of a results folder <date>_sf<N>_<product>_<label>: 0 baseline, 1 tuned design, 2 tuned queries."""
    label = folder.name.split("_", 3)[-1] if folder.name.count("_") >= 3 else ""
    return max(i for i, (k, _, _) in enumerate(TRACKS) if label.startswith(k))


def series_name(folder, m):
    """Product, plus the track for the tuned tracks."""
    t = track_of(folder)
    return m.get("product", "?") + (f" {TRACKS[t][1]}" if t else "")


def read_metrics(folder):
    return {r["metric"]: r["value"] for r in csv.DictReader(open(folder / "metrics.csv"))}


def best_times(folder):
    best = {}
    for r in csv.DictReader(open(folder / "timings.csv")):
        if r["status"] == "ok":
            q, s = r["query"], float(r["seconds"])
            best[q] = min(best.get(q, s), s)
    return best


def unfinished(m):
    """query -> time limit of the queries that never finished in time (from metrics.csv)."""
    return {q: float(v) for q, v in (x.split(":") for x in m.get("queries_not_finished_list", "").split())}


def stops(folder):
    """query -> (status, seconds it ran) for each query that did not finish, from its first attempt in timings.csv
    (status timeout: it reached its time limit; spill_limit: the product stopped it, no free disk for its spill)."""
    out = {}
    for r in csv.DictReader(open(folder / "timings.csv")):
        if r["status"] not in ("ok", "skipped") and r["query"] not in out:
            out[r["query"]] = (r["status"], float(r["seconds"]))
    return out


def why(status, product, seconds, limit):
    """Who stopped a query and why, in plain words: (who, why)."""
    if status == "spill_limit":
        return f"{product} stopped it itself", f"after {seconds:.0f} s: not enough free disk for its temporary data"
    if status == "timeout":
        return "not finished", f"stopped at the {limit:.0f} s time limit"
    return f"{product} failed it", f"after {seconds:.0f} s ({status})"


def total_note(m, value_word):
    """Lines of the note above a total that is a lower bound: which queries did not finish, who stopped them, why."""
    st = stops(m["folder"])
    if not st:
        return None
    limit = max(unfinished(m).values(), default=900.0)
    qs = sorted(st, key=int)
    names = " and ".join([", ".join(str(int(q)) for q in qs[:-1]), str(int(qs[-1]))] if len(qs) > 1 else [str(int(qs[0]))])
    word = "queries" if len(qs) > 1 else "query"
    if all(v[0] == "spill_limit" for v in st.values()):
        head = [f"{m.get('product', '?')} stopped {word} {names} itself:", "not enough free disk for its temporary data."]
    elif all(v[0] == "timeout" for v in st.values()):
        head = [f"{word.capitalize()} {names} reached the {limit:.0f} s limit."]
    else:
        head = [f"{word.capitalize()} {names} did not finish."]
    return head + [f"{'Each' if len(qs) > 1 else 'It'} is counted at {limit:.0f} s, so the real {value_word} is higher."]


def cell(m, key, f):
    flag = LOWER_BOUND.get(key)
    return ("≥ " if flag and m.get(flag) == "yes" else "") + fmt(m.get(key), f)


READ = {   # the "how to read" line under the title of each chart
    "power_run": "How to read: one bar per product; the bar is the total time of the 99 queries, so lower is better",
    "geomean": "How to read: one bar per product; the bar is the time of a typical query, so lower is better",
    "load": "How to read: one bar per product; the bar is the time to load the flat files, so lower is better",
    "storage": "How to read: one bar per product; the bar is the space the data takes, so lower is better",
}

CHARTS = [   # metric, title, unit, file
    ("power_best_iteration_seconds", "Power run, 99 queries, best of 3 iterations", "s", "power_run"),
    ("geomean_best_per_query_seconds", "Geometric mean of the best time per query (all 99)", "s", "geomean"),
    ("load_seconds", "Bulk load of the flat files", "s", "load"),
    ("stored_bytes", "Size in the database (Vertica: all projections; Firebolt: compressed tables)", "GB", "storage"),
]


def write_charts(runs, folder):
    """Baseline runs: grouped columns per scale factor, one color per product. Tuned tracks
    (when present): per scale factor, the tracks as groups; a product without its own run for
    a track shows its most tuned run below it (Firebolt has no rewritten-queries track).
    Per track and scale factor: one ratio chart, first product against the second. Returns Markdown lines."""
    folder.mkdir(parents=True, exist_ok=True)
    products, scales = [], []
    for _, m, _ in runs:
        p, sf = m.get("product", "?"), m.get("scale_factor", "?")
        products.append(p) if p not in products else None
        scales.append(sf) if sf not in scales else None
    scales.sort(key=lambda x: float(x) if x.replace(".", "").isdigit() else 0)
    by = {(m.get("product", "?"), m.get("scale_factor"), m["track"]): (m, b) for _, m, b in runs}

    def pick(p, sf, t):   # run of product p at scale sf for track t, else its most tuned run below t
        for k in range(t, -1, -1):
            if (p, sf, k) in by:
                return by[(p, sf, k)], k
        return None, None

    lines = []
    for key, title, unit, name in CHARTS:
        vals = [[by.get((p, sf, 0), ({}, {}))[0].get(key) for sf in scales] for p in products]
        values = [[float(v) / (1e9 if unit == "GB" else 1) if v else None for v in row] for row in vals]
        if not any(v is not None for row in values for v in row):
            continue
        flag = LOWER_BOUND.get(key)
        lower = [[bool(flag and by.get((p, sf, 0), ({}, {}))[0].get(flag) == "yes") for sf in scales] for p in products]
        notes = {}
        for i, p in enumerate(products):
            for g, sf in enumerate(scales):
                if lower[i][g]:
                    tn = total_note(by[(p, sf, 0)][0], "total" if name == "power_run" else "value")
                    if tn:
                        notes[(i, g)] = tn
        charts.grouped_columns(title + " (baseline)", unit, [f"SF{sf}" for sf in scales], products, values,
                               folder / f"{name}.svg",
                               "Same machine, flat files, queries and procedure; lower is better"
                               + ("; ≥ = lower bound: the note above the bar says why" if any(map(any, lower)) else ""),
                               lower=lower, read=READ[name], notes=notes)
        lines.append(f"![{title}]({folder.name}/{name}.svg)")
    for sf in scales:
        tracks = sorted({t for (_, s, t) in by if s == sf})
        if tracks != [0]:
            for key, title, unit, name in CHARTS[:2]:
                values, lower, notes = [], [], {}
                for i, p in enumerate(products):
                    row, low = [], []
                    for g, t in enumerate(tracks):
                        got, _ = pick(p, sf, t)
                        m = got[0] if got else None
                        row.append(float(m[key]) if m and m.get(key) else None)
                        flag = LOWER_BOUND.get(key)
                        low.append(bool(m and flag and m.get(flag) == "yes"))
                        if low[-1]:
                            tn = total_note(m, "total" if name == "power_run" else "value")
                            if tn:
                                notes[(i, g)] = tn
                    values.append(row)
                    lower.append(low)
                fallback = [p for p in products for t in tracks if pick(p, sf, t)[1] not in (t, None)]
                charts.grouped_columns(f"SF{sf}: {title}, baseline and tuned", unit,
                                       [TRACKS[t][2] for t in tracks], products, values,
                                       folder / f"sf{sf}_tracks_{name}.svg",
                                       "Lower is better; ≥ = lower bound: the note above the bar says why"
                                       + (f"; {', '.join(sorted(set(fallback)))}: most tuned run of the product where it has no run of that track"
                                          if fallback else ""), lower=lower, notes=notes,
                                       read=READ[name].replace("one bar per product", "one bar per product in each step of tuning"))
                lines.append(f"![SF{sf} {title}, tracks]({folder.name}/sf{sf}_tracks_{name}.svg)")
        # per track: first product (its run of that track) against the second (its most tuned run up to that track)
        for t in tracks:
            if len(products) < 2 or (products[0], sf, t) not in by:
                continue
            (m0, b0), _ = pick(products[0], sf, t)
            got, k1 = pick(products[1], sf, t)
            if not got:
                continue
            m1, b1 = got
            u0, u1 = unfinished(m0), unfinished(m1)
            b0, b1 = {**u0, **b0}, {**u1, **b1}
            p0, p1 = m0["series"], m1["series"]
            qs = sorted(set(b0) & set(b1), key=lambda q: int(q))
            ratios = [b1[q] / b0[q] if b0[q] > 0 else None for q in qs]
            low = [(q in u0) or (q in u1) for q in qs]
            rnotes = {}
            for q in qs:
                for (m_, u_, other, b_other) in ((m0, u0, m1, b1), (m1, u1, m0, b0)):
                    if q in u_ and q in stops(m_["folder"]):
                        st, sec = stops(m_["folder"])[q]
                        who, wy = why(st, m_.get("product", "?"), sec, u_[q])
                        tail = (f"{other.get('product', '?')}: {b_other[q]:.1f} s" if q not in unfinished(other)
                                else f"{other.get('product', '?')}: did not finish either")
                        rnotes[int(q)] = [f"Query {int(q)}: {who}", wy, tail]
            name = f"sf{sf}_ratio_{TRACKS[t][1].replace(' ', '_')}"
            charts.ratio_bars(f"SF{sf}: {p0} vs {p1}, how many times faster per query (best time)",
                              [int(q) for q in qs], ratios, [p0, p1], folder / f"{name}.svg",
                              "Same machine, flat files and procedure; client wall clock per query; a query that did "
                              "not finish counts with its time limit", lower=low, notes=rnotes,
                              read="How to read: one bar per query; the taller the bar, the more times faster that product "
                                   "(log scale); a very short bar = about the same time")
            lines.append(f"![SF{sf} {p0} vs {p1} per query]({folder.name}/{name}.svg)")
    return lines


def main(argv):
    out_path = Path("COMPARISON.md")
    if "-o" in argv:
        i = argv.index("-o")
        out_path = Path(argv[i + 1])
        del argv[i:i + 2]
    folders = [Path(a) for a in argv]
    if len(folders) < 2:
        sys.exit(__doc__)
    runs = [(f, read_metrics(f), best_times(f)) for f in folders]
    for f, m, _ in runs:
        m["series"] = series_name(f, m)
        m["track"] = track_of(f)
        m["folder"] = f
    names = [f"{m['series']} SF{m.get('scale_factor', '?')}" for _, m, _ in runs]

    out = ["# TPC-DS comparison", "",
           "Same toolkit, data, queries (`dsqgen -QUALIFY Y`), procedure and machine for every "
           "column; the settings of each run are in its results folder. Generated by "
           "`./tpcds.sh compare`; the analysis is in README.md (Results) and BLOG.md. A query that did not finish "
           "within its time limit counts with its limit: totals marked ≥ are lower bounds, "
           "such a query shows as > limit.", "",
           "| | " + " | ".join(names) + " |", "|---|" + "---:|" * len(runs)]
    for key, label, f in KEY_METRICS:
        out.append(f"| {label} | " + " | ".join(cell(m, key, f) for _, m, _ in runs) + " |")
    out.append("| Results folder | " + " | ".join(f"[{f.name}]({f.as_posix()}/summary.md)" for f, _, _ in runs) + " |")

    settings = sorted({k for _, m, _ in runs for k in m if k.startswith("setting_")})
    if settings:
        out += ["", "## Settings", "", "| | " + " | ".join(names) + " |", "|---|" + "---|" * len(runs)]
        for k in settings:
            label = k[len("setting_"):].replace("_", " ")
            out.append(f"| {label} | " + " | ".join(m.get(k, "-") for _, m, _ in runs) + " |")

    hw = [("machine", "Machine"), ("cpu", "CPU"), ("memory", "Memory"), ("storage", "Storage"), ("os", "OS")]
    out += ["", "## Hardware", "", "| | " + " | ".join(names) + " |", "|---|" + "---|" * len(runs)]
    for k, label in hw:
        out.append(f"| {label} | " + " | ".join(m.get(k, "-") for _, m, _ in runs) + " |")

    out += ["", "## Charts", ""] + write_charts(runs, out_path.parent / "charts")

    queries = sorted({q for _, _, b in runs for q in b})
    out += ["", "## Best time per query (seconds)", "",
            "| Query | " + " | ".join(names) + " |", "|---:|" + "---:|" * len(runs)]
    for q in queries:
        cells = [f"{b[q]:.3f}" if q in b else (f"> {unfinished(m)[q]:.0f}" if q in unfinished(m) else "FAILED")
                 for _, m, b in runs]
        out.append(f"| {int(q)} | " + " | ".join(cells) + " |")
    out.append("")
    out_path.write_text("\n".join(out))
    print(f"wrote {out_path}")


if __name__ == "__main__":
    main(sys.argv[1:])
