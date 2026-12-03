"""Take 09 - the verdict: a scoreboard of every run (Vertica faster in each, every query answered; Firebolt stopped
queries itself in 3 of 4 runs), then Firebolt's strengths (the faster typical query, faster load, less space, cheap
indexes; the outlier risk), then the minimum-numbers note (one node, one machine)."""
from kit import *
from scenes.common import tile, factor_badge, cross
import facts as F


RUNS = (("sf10", "SF10 · as delivered"), ("base", "SF100 · as delivered"), ("design", "SF100 · tuned design"),
        ("rewrite", "SF100 · tuned + rewritten queries"))
CX = {"run": -6.3, "vertica": -1.0, "firebolt": 2.15, "factor": 5.45}


def build(f, tk):
    # owner 2026-12-03: make plain that Vertica was faster in every run and always finished, while Firebolt stopped
    # queries itself in 3 of its 4 runs: one scoreboard, every run of the benchmark
    f.head(["So, what did ", ("we find?", AMBER)])
    vmax = max(max(F.best("vertica", t).values()) for t, _ in RUNS)
    hdr = VGroup(caps("run · 99 queries, best of 3 rounds", size=10, color=GRAY_TEXT, spacing=0.18).move_to([CX["run"], 1.75, 0], aligned_edge=LEFT),
                 caps("Vertica", size=13, color=VERT, spacing=0.22).move_to([CX["vertica"], 1.75, 0]),
                 caps("Firebolt", size=13, color=FB, spacing=0.22).move_to([CX["firebolt"], 1.75, 0]),
                 caps("Vertica faster by", size=10, color=VERT, spacing=0.18).move_to([CX["factor"], 1.75, 0]))
    rule = Line([CX["run"], 1.5, 0], [6.6, 1.5, 0]).set_stroke(GRAY_DIM, 1, 0.6)
    names, vcol, fcol, facs, lines = VGroup(), VGroup(), VGroup(), VGroup(), VGroup()
    for i, (tr, lab) in enumerate(RUNS):
        y = 1.1 - i * 0.62
        names.add(body(lab, size=16, color=WHITE_SOFT).move_to([CX["run"], y, 0], aligned_edge=LEFT))
        v, fb_, lb = F.total("vertica", tr), F.total("firebolt", tr), F.lower_bound("firebolt", tr)
        vcol.add(VGroup(check(0.26, OS), num(F.fmt_s(v), size=20, color=VERT), body("all 99", size=13, color=GRAY_TEXT)
                        ).arrange(RIGHT, buff=0.16).move_to([CX["vertica"], y, 0]))
        nst = len(F.unfinished("firebolt", tr))
        fpart = [cross(0.2, CORAL), num(F.fmt_s(fb_, lb), size=20, color=FB), body(f"{nst} stopped by Firebolt", size=13, color=CORAL)] if nst else \
                [check(0.26, OS), num(F.fmt_s(fb_), size=20, color=FB), body("all 99", size=13, color=GRAY_TEXT)]
        fcol.add(VGroup(*fpart).arrange(RIGHT, buff=0.16).move_to([CX["firebolt"], y, 0]))
        facs.add(factor_badge(("≥ " if lb else "") + f"{fb_ / v:.1f}×", VERT, size=20).move_to([CX["factor"], y, 0]))
        if i < len(RUNS) - 1:
            lines.add(Line([CX["run"], y - 0.31, 0], [6.6, y - 0.31, 0]).set_stroke(GRAY_DIM, 0.8, 0.35))
    f.at(tk, "Vertica answered every query")
    f.play(FadeIn(hdr), Create(rule), FadeIn(names), FadeIn(lines),
           LaggedStart(*[FadeIn(r, shift=RIGHT * 0.1) for r in vcol], lag_ratio=0.2), run_time=1.0)
    f.at(tk, "with the lower total each time")
    f.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.1) for r in fcol], lag_ratio=0.2), run_time=0.9)
    f.at(tk, "a third of Firebolt's as delivered")
    f.play(LaggedStart(*[FadeIn(b, scale=0.8) for b in facs[:3]], lag_ratio=0.15), run_time=0.6)
    f.play(Indicate(facs[1], color=VERT, scale_factor=1.15), run_time=0.6)
    f.at(tk, "about half of it with both systems fully tuned")
    f.play(FadeIn(facs[3], scale=0.8), run_time=0.4)
    f.play(Indicate(facs[3], color=VERT, scale_factor=1.15), run_time=0.6)
    f.at(tk, "with no query over seventy seconds")
    l1 = rich([("Vertica: ", VERT), (f"every query, every round, every run · slowest query {vmax:.0f} s", WHITE_SOFT)], size=18).move_to([0, -1.25, 0])
    f.play(FadeIn(l1, shift=UP * 0.1), run_time=0.45)
    f.at(tk, "Its strength is predictability")
    nfail = sum(1 for t, _ in RUNS if F.unfinished("firebolt", t))
    l2 = rich([("Firebolt: ", FB), (f"stopped queries itself in {nfail} of its {len(RUNS)} runs", CORAL)], size=18).move_to([0, -1.7, 0])
    f.play(FadeIn(l2, shift=UP * 0.1), run_time=0.45)
    f.sub([("Vertica: ", VERT), ("faster in every run, every query answered", WHITE_SOFT)])

    # Firebolt's strengths, as spoken
    f.at(tk, "Firebolt's engine is faster on the typical query")
    lv, lf = float(F.metrics("vertica", "base")["load_seconds"]), float(F.metrics("firebolt", "base")["load_seconds"])
    gbv, gbf = F.tune_info("vertica")["base_gb"], F.tune_info("firebolt")["base_gb"]
    ft = VGroup(tile("Firebolt · typical query, tuned", f"{F.geomean('firebolt', 'rewrite'):.2f} s", FB, w=3.9, h=1.2,
                     sub=f"Vertica {F.geomean('vertica', 'rewrite'):.2f} s"),
                tile("Firebolt · load · size", f"{lf:.0f} s · {gbf:.1f} GB", FB, w=3.9, h=1.2, sub=f"Vertica {lv:.0f} s · {gbv:.1f} GB"),
                tile("Firebolt · indexes built in", f"{F.tune_info('firebolt')['seconds']:.0f} s", FB, w=3.9, h=1.2,
                     sub=f"Vertica's design {F.tune_info('vertica')['seconds']:.0f} s")
                ).arrange(RIGHT, buff=0.3).move_to([0.35, -2.65, 0])
    f.play(FadeIn(ft[0], shift=UP * 0.1), run_time=0.45)
    f.at(tk, "it loads faster")
    f.play(FadeIn(ft[1], shift=UP * 0.1), run_time=0.45)
    f.at(tk, "its indexes are cheap to build")
    f.play(FadeIn(ft[2], shift=UP * 0.1), run_time=0.45)
    f.at(tk, "Its risk is the outlier")
    f.sub([("Vertica: ", VERT), ("faster, predictable", WHITE_SOFT), ("   ·   ", GRAY_DIM), ("Firebolt: ", FB), ("fast typical query, with outliers", WHITE_SOFT)])

    f.at(tk, "These are minimum numbers for Vertica", early=0.3)
    f.clear_stage(run_time=0.4)
    f.head(["Minimum numbers ", ("for Vertica.", VERT)], sub="one node · one machine · one query stream")
    one = VGroup(*[card(1.3, 1.6, VERT if i == 0 else GRAY_DIM, dashed=i > 0) for i in range(4)]).arrange(RIGHT, buff=0.3).move_to([0, 0.2, 0])
    labs = VGroup(*[body("this test" if i == 0 else "more nodes", size=13, color=VERT if i == 0 else GRAY_TEXT).move_to(c) for i, c in enumerate(one)])
    f.play(FadeIn(one[0]), FadeIn(labs[0]), run_time=0.4)
    f.at(tk, "More nodes and more memory add capacity")
    f.play(LaggedStart(*[FadeIn(VGroup(c, l)) for c, l in zip(one[1:], labs[1:])], lag_ratio=0.2), run_time=0.8)
    f.at(tk, "the right choice depends on the workload")
    end = rich([("The right choice depends on the workload: ", WHITE_SOFT), ("measure your own.", AMBER)], size=28).move_to([0, -2.2, 0])
    f.play(FadeIn(end, shift=UP * 0.1), run_time=0.5)
