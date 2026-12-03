"""Take 09 - the verdict: Vertica first (every query, the lower total in every round, no query over 70 s), then
Firebolt (the faster typical query, faster load, less space, cheap indexes; the outlier risk), then the minimum-numbers
note (one node, one machine)."""
from kit import *
from scenes.common import tile
import facts as F


def build(f, tk):
    f.head(["So, what did ", ("we find?", AMBER)])
    tv = [F.total("vertica", t) for t in F.TRACKS]
    tf = [F.total("firebolt", t) for t in F.TRACKS]
    vmax = max(max(F.best("vertica", t).values()) for t in F.TRACKS)
    f.at(tk, "Vertica answered every query")
    hv = caps("Vertica", size=14, color=VERT, spacing=0.22).move_to([-3.6, 1.9, 0])
    vt = VGroup(tile("Finished, every round", "99 of 99", VERT, w=3.4),
                tile("Lower total, every round", f"{tv[0]:.0f} · {tv[1]:.0f} · {tv[2]:.0f} s", VERT, w=3.4,
                     sub=f"Firebolt ≥ {tf[0]:,.0f} · ≥ {tf[1]:,.0f} · {tf[2]:.0f} s"),
                tile("Slowest query", f"{vmax:.0f} s", VERT, w=3.4, sub="no query over 70 s")
                ).arrange(DOWN, buff=0.18).move_to([-3.6, -0.35, 0])
    f.play(FadeIn(hv), FadeIn(vt[0], shift=UP * 0.1), run_time=0.45)
    f.at(tk, "with the lower total each time")
    f.play(FadeIn(vt[1], shift=UP * 0.1), run_time=0.45)
    f.at(tk, "with no query over seventy seconds")
    f.play(FadeIn(vt[2], shift=UP * 0.1), run_time=0.45)
    f.at(tk, "Its strength is predictability")
    f.sub([("Vertica: ", VERT), ("predictable", WHITE_SOFT)])

    f.at(tk, "Firebolt's engine is faster on the typical query")
    lv, lf = float(F.metrics("vertica", "base")["load_seconds"]), float(F.metrics("firebolt", "base")["load_seconds"])
    gbv, gbf = F.tune_info("vertica")["base_gb"], F.tune_info("firebolt")["base_gb"]
    hf = caps("Firebolt", size=14, color=FB, spacing=0.22).move_to([3.6, 1.9, 0])
    ft = VGroup(tile("Typical query, fully tuned", f"{F.geomean('firebolt', 'rewrite'):.2f} s", FB, w=3.4,
                     sub=f"Vertica {F.geomean('vertica', 'rewrite'):.2f} s"),
                tile("Load · size", f"{lf:.0f} s · {gbf:.1f} GB", FB, w=3.4, sub=f"Vertica {lv:.0f} s · {gbv:.1f} GB"),
                tile("Indexes built in", f"{F.tune_info('firebolt')['seconds']:.0f} s", FB, w=3.4,
                     sub=f"Vertica's design {F.tune_info('vertica')['seconds']:.0f} s")
                ).arrange(DOWN, buff=0.18).move_to([3.6, -0.35, 0])
    f.play(FadeIn(hf), FadeIn(ft[0], shift=UP * 0.1), run_time=0.45)
    f.at(tk, "it loads faster")
    f.play(FadeIn(ft[1], shift=UP * 0.1), run_time=0.45)
    f.at(tk, "its indexes are cheap to build")
    f.play(FadeIn(ft[2], shift=UP * 0.1), run_time=0.45)
    f.at(tk, "Its risk is the outlier")
    f.sub([("Vertica: ", VERT), ("predictable", WHITE_SOFT), ("   ·   ", GRAY_DIM), ("Firebolt: ", FB), ("fast, with outliers", WHITE_SOFT)])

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
