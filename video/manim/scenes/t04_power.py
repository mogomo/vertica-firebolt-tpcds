"""Take 04 - the power run, as delivered (baseline, SF100): round 1 replayed as recorded (Firebolt stalls on query 38,
its disk guard stops it; again on 85; Vertica finishes all 99), then the official result: best of 3 rounds, a query
that did not finish counted at its 900 s limit."""
from kit import *
from scenes.common import factor_badge
from scenes.dash import Dashboard, stopped
import facts as F


def build(f, tk):
    f.head(["The power run, ", ("as delivered.", AMBER)], sub="SF100 · round 1, replayed as recorded")
    d = Dashboard(f, "base", "SF100, baseline, round 1", callouts=[
        stopped("base", "38", (1010, 17)),
        stopped("base", "85", (1075, 52)),
    ], bands=("38", "72", "85"))
    d.show()
    f.at(tk, "Firebolt starts faster")
    t38 = d.start_of("firebolt", "38")
    d.run_to(t38 + 15, f.cue(tk, "Then it reaches query thirty-eight", end=True))
    f.at(tk, "and stops")
    d.run_to(d.end_of("vertica"), f.cue(tk, "in six hundred and sixty-one seconds", end=True), min_time=3.0)
    d.run_to(d.end_of("firebolt"), f.cue(tk, "its total is at least"), min_time=3.0)   # then the end state stays ~6 s

    # the official result
    f.at(tk, "At scale factor ten", early=0.5)
    d.hide()
    vb, fbb = F.total("vertica", "base"), F.total("firebolt", "base")
    f.head(["Best of 3 rounds: ", ("Vertica, every query.", VERT)], sub="SF100 · 99 queries · ≥: Firebolt stopped 2 queries itself, each counted as 900 s")
    rows = SpeedRows([("Vertica", "99 of 99 finished", vb, VERT, F.fmt_s(vb)),
                      ("Firebolt", "97 of 99 · it stopped 2 itself", fbb, FB, F.fmt_s(fbb, True))], higher=False, top=0.9)
    f.play(rows.show(0), rows.show(1), run_time=0.7)
    fl = factor_line([("Vertica: ", VERT), (f"≥ {fbb / vb:.1f}× faster", AMBER), (" on the whole workload", WHITE_SOFT)], y=-1.35)
    f.play(FadeIn(fl, shift=UP * 0.1), run_time=0.4)
    v10, f10 = F.total("vertica", "sf10"), F.total("firebolt", "sf10")
    s10 = sorted(F.unfinished("firebolt", "sf10"))
    sf10 = rich([("SF10: ", GRAY_TEXT), (f"Vertica {F.fmt_s(v10)}", VERT), (f" · Firebolt {F.fmt_s(f10, True)}", FB),
                 (f" · ≥ {f10 / v10:.1f}× faster · Firebolt stopped query {', '.join(str(int(q)) for q in s10)} there too", GRAY_TEXT)],
                size=17, weight=NORMAL).move_to([0, -2.2, 0])
    f.play(FadeIn(sf10, shift=UP * 0.1), run_time=0.4)
    f.at(tk, "The first verdict")
    verdict = rich([("For the whole workload, ", WHITE_SOFT), ("Vertica is clearly ahead.", VERT)], size=28).move_to([0, -3.0, 0])
    f.play(FadeIn(verdict, shift=UP * 0.1), run_time=0.5)
    rows.stop()
