"""
facts.py - every number and every trace on screen, read from the repository's results/ folders (nothing typed).

    python facts.py      # print what the video shows, to check against README "Results"

Runs (SF100 unless noted), as in the README: baseline, tuned design (same queries), tuned design + rewritten queries.
A query that did not finish counts with its limit (900 s); totals that contain one are lower bounds.
"""
from __future__ import annotations

import csv
import math
from functools import lru_cache
from pathlib import Path

RESULTS = Path(__file__).resolve().parents[2] / "results"
LIMIT = 900.0

RUNS = {
    ("vertica", "base"): "20261201-1956_sf100_vertica_tuned",
    ("firebolt", "base"): "20261201-2149_sf100_firebolt_tuned",
    ("vertica", "design"): "20261202-0240_sf100_vertica_trackA_projections",
    ("firebolt", "design"): "20261203-1121_sf100_firebolt_trackA_aggidx",
    ("vertica", "rewrite"): "20261202-0313_sf100_vertica_trackB_tuned_queries",
    ("firebolt", "rewrite"): "20261203-1149_sf100_firebolt_trackB_tuned_queries",
    ("vertica", "sf10"): "20261201-1655_sf10_vertica_tuned",
    ("firebolt", "sf10"): "20261201-2117_sf10_firebolt_tuned",
}
TRACKS = ("base", "design", "rewrite")


@lru_cache(None)
def _rows(prod: str, track: str):
    return list(csv.DictReader(open(RESULTS / RUNS[(prod, track)] / "timings.csv")))


@lru_cache(None)
def metrics(prod: str, track: str) -> dict:
    return {r["metric"]: r["value"] for r in csv.DictReader(open(RESULTS / RUNS[(prod, track)] / "metrics.csv"))}


@lru_cache(None)
def best(prod: str, track: str) -> dict:
    """Best time of every query ("01".."99"); a query that did not finish: LIMIT."""
    b = {}
    for r in _rows(prod, track):
        s = float(r["seconds"]) if r["status"] == "ok" else LIMIT
        b[r["query"]] = min(b.get(r["query"], 1e9), s)
    return b


def unfinished(prod: str, track: str) -> set:
    return {r["query"] for r in _rows(prod, track) if r["status"] != "ok"}


def total(prod: str, track: str) -> float:
    """The best iteration, 99 queries (README "99 queries, best of 3 iterations")."""
    return float(metrics(prod, track)["power_best_iteration_seconds"])


def lower_bound(prod: str, track: str) -> bool:
    return metrics(prod, track).get("power_best_iteration_is_lower_bound") == "yes"


def geomean(prod: str, track: str) -> float:
    b = best(prod, track)
    return math.exp(sum(math.log(max(v, 1e-3)) for v in b.values()) / len(b))


def trace(prod: str, track: str, iteration: int = 1) -> list:
    """One iteration as recorded: (query, start s, end s, status) in run order; a query stopped by the limit or the
    disk guard ends where it stopped. The client wall clock of each query, back to back."""
    out, t = [], 0.0
    for r in _rows(prod, track):
        if int(r["iteration"]) != iteration:
            continue
        s = float(r["seconds"])
        out.append((r["query"], t, t + s, r["status"]))
        t += s
    return out


SCENE_DATA = Path(__file__).resolve().parents[2] / "private" / "story" / "scene_data"   # run history, not published


@lru_cache(None)
def temp_gb(prod: str, track: str, iteration: int = 1) -> list:
    """Temporary files on the data disk during one iteration, as [(trace second, GB)]: the drop of free space on the
    data disk since the iteration started (the runs only read, so the drop is spill and temp files), from the 0.5 s
    host samples of the run history (private/story/scene_data/<run>/samples.tsv, not in the repository). Each sample
    is placed on the trace clock (facts.trace) by the query it fell in: its share of that query's wall-clock window.
    [] when the run history is not on this machine."""
    d = SCENE_DATA / RUNS[(prod, track)]
    if not (d / "samples.tsv").exists():
        return []
    win = {}
    for line in open(d / "events.tsv"):
        f = line.rstrip("\n").split("\t")
        if f[1] in ("query_start", "query_end"):
            it, q = f[2].split()[:2]
            if int(it) == iteration:
                win.setdefault(q, [None, None])[0 if f[1] == "query_start" else 1] = int(f[0]) / 1000
    tr = trace(prod, track, iteration)
    spans = [(win[q][0], win[q][1], s, e) for q, s, e, _ in tr if q in win and None not in win[q]]
    w0, w1 = spans[0][0], spans[-1][1]
    rows = [r for r in csv.DictReader(open(d / "samples.tsv"), delimiter="\t") if w0 - 1 <= int(r["epoch_ms"]) / 1000 <= w1]
    free0 = int(rows[0]["free_1"])
    out, k = [], 0
    for r in rows:
        w = int(r["epoch_ms"]) / 1000
        while k + 1 < len(spans) and w >= spans[k + 1][0]:
            k += 1
        ws, we, s, e = spans[k]
        t = s + (e - s) * min(1.0, max(0.0, (w - ws) / max(we - ws, 1e-6)))
        out.append((t, max(0.0, (free0 - int(r["free_1"])) / 1e9)))
    return out


def clearly_faster(track: str, margin: float = 1.5) -> tuple[int, int, int]:
    """(Vertica faster by more than margin, Firebolt faster by more than margin, within margin)."""
    v, f = best("vertica", track), best("firebolt", track)
    vw = sum(f[q] - v[q] > margin for q in v)
    fw = sum(v[q] - f[q] > margin for q in v)
    return vw, fw, len(v) - vw - fw


@lru_cache(None)
def spilled_gb(track: str = "base", iteration: int = 1) -> dict:
    """Firebolt: bytes spilled to disk per query (engine query history), in GB."""
    out = {}
    for r in csv.DictReader(open(RESULTS / RUNS[("firebolt", track)] / "query_history.csv")):
        lab = r["query_label"].rsplit("_", 2)
        if len(lab) == 3 and lab[1] == str(iteration):
            out[lab[2]] = int(r["spilled_bytes"] or 0) / 1e9
    return out


def tune_info(prod: str) -> dict:
    m = metrics(prod, "design")
    return {"seconds": float(m.get("tune_seconds", "nan")), "gb": int(m.get("tuned_stored_bytes", "0")) / 1e9,
            "base_gb": int(m["stored_bytes"]) / 1e9}


def fmt_s(v: float, lb: bool = False) -> str:
    s = f"{v:,.1f} s" if v < 100 else f"{v:,.1f} s"
    return ("≥ " if lb else "") + s


if __name__ == "__main__":
    for tr in TRACKS:
        for p in ("vertica", "firebolt"):
            print(f"{tr:8s} {p:9s} total {fmt_s(total(p, tr), lower_bound(p, tr)):>12s}  geomean {geomean(p, tr):.2f} s"
                  f"  unfinished {sorted(unfinished(p, tr)) or '-'}")
        print(f"         clearly faster V/F/within: {clearly_faster(tr)}")
    for p in ("vertica", "firebolt"):
        tr = trace(p, "base")
        print(f"{p} base iteration 1 as recorded: {tr[-1][2]:.1f} s, {sum(s == 'ok' for *_, s in tr)} finished")
    sp = spilled_gb()
    print("Firebolt spilled GB, base iteration 1:", {q: round(v, 1) for q, v in sp.items() if v > 1})
    for p in ("vertica", "firebolt"):
        print(p, "tuned design", tune_info(p))
