"""Take 07 - step 1, a tuned design with the same queries, both systems side by side: what each got (with its build
time and size), which queries each optimizer used it for, one before/after, round 1 of the tuned-design runs replayed (Firebolt stalls again on 38 and 85), then the totals of
the first two tracks."""
from kit import *
from scenes.common import Tracks, before_after
from scenes.dash import Dashboard, stopped
import facts as F

USED_F = ["4", "11", "23", "28", "38", "74", "87", "88", "99"]      # README "Tuned for the workload"
USED_V = ["4", "11"]


def column(title, color, items, foot, x):
    hd = caps(title, size=13, color=color, spacing=0.22)
    cards = VGroup(*[VGroup(card(5.6, 0.62, color, radius=0.08), body(t, size=15, color=WHITE_SOFT)) for t in items])
    for c in cards:
        c[1].move_to(c[0]).align_to(c[0].box, LEFT).shift(RIGHT * 0.25)
    cards.arrange(DOWN, buff=0.14)
    ft = body(foot, size=14, color=color)
    g = VGroup(hd, cards, ft).arrange(DOWN, buff=0.22).move_to([x, -0.2, 0])
    g.cards, g.foot = cards, ft
    return g


def tiles(qs, used, color, x, label):
    row = VGroup()
    for q in qs:
        t = VGroup(RoundedRectangle(corner_radius=0.05, width=0.5, height=0.38).set_stroke(color if q in used else GRAY_DIM, 1.2)
                   .set_fill(color if q in used else BG, 0.3 if q in used else 1), num(q, size=12, color=WHITE_SOFT if q in used else GRAY_DIM))
        t[1].move_to(t[0])
        row.add(t)
    row.arrange(RIGHT, buff=0.08)
    lab = caps(label, size=10, color=color, spacing=0.18)
    return VGroup(lab, row).arrange(DOWN, buff=0.12).move_to([x, -2.55, 0])


def build(f, tk):
    f.head(["Step 1: a tuned design, ", ("same queries.", AMBER)], sub="each system tuned for the queries it lost, from its profiles")
    tv, tf = F.tune_info("vertica"), F.tune_info("firebolt")
    left = column("Vertica · projections", VERT,
                  ["live aggregate projections per customer and day", "live aggregate projections per sales day",
                   "date-sorted copies of store_sales, catalog_sales", "item/customer-sorted copies of the sales tables"],
                  f"built in {tv['seconds']:.0f} s · {tv['base_gb']:.1f} → {tv['gb']:.1f} GB", -3.55)
    right = column("Firebolt · aggregating indexes", FB,
                   ["3 indexes per customer and day (one per sales table)", "index for query 88: time, household, store",
                    "index for query 28: quantity and price bands", "index for query 99: shipping-delay buckets"],
                   f"built in {tf['seconds']:.0f} s · {tf['base_gb']:.1f} → {tf['gb']:.1f} GB · 3 more candidates dropped", 3.55)
    f.at(tk, "Vertica got live aggregate projections")
    f.play(FadeIn(left[0]), LaggedStart(*[FadeIn(c, shift=RIGHT * 0.1) for c in left.cards], lag_ratio=0.15), run_time=0.9)
    f.play(FadeIn(left.foot), run_time=0.3)
    f.at(tk, "Firebolt got six aggregating indexes")
    f.play(FadeIn(right[0]), LaggedStart(*[FadeIn(c, shift=LEFT * 0.1) for c in right.cards], lag_ratio=0.15), run_time=0.9)
    f.play(FadeIn(right.foot), run_time=0.3)
    f.at(tk, "The queries stayed exactly the same")
    f.sub("the generated queries, unchanged · each optimizer decides by itself what to use")

    # what each optimizer used
    f.at(tk, "Firebolt's optimizer used its indexes in nine queries", early=0.3)
    f.play(FadeOut(VGroup(left, right)), run_time=0.4)
    f.head(["Used by each ", ("optimizer.", AMBER)])
    tf_ = tiles(USED_F, USED_F, FB, 3.3, "Firebolt · used in 9 queries")
    tv_ = tiles(USED_F, USED_V, VERT, -3.3, "Vertica · used in parts of 2 queries")
    tf_.move_to([3.3, 1.0, 0]); tv_.move_to([-3.3, 1.0, 0])
    f.play(FadeIn(tf_, shift=UP * 0.1), run_time=0.5)
    f.at(tk, "query eighty-eight went from almost nine seconds")
    b88, a88 = F.best("firebolt", "base")["88"], F.best("firebolt", "design")["88"]
    r88 = before_after("Firebolt · query 88", FB, f"{b88:.1f} s", f"{a88:.1f} s", 3.3, -0.4)
    f.play(FadeIn(r88, shift=UP * 0.1), run_time=0.45)
    f.at(tk, "Vertica's optimizer used the new projections only in parts of two queries")
    f.play(FadeIn(tv_, shift=UP * 0.1), run_time=0.5)
    b4, a4 = F.best("vertica", "base")["04"], F.best("vertica", "design")["04"]
    r4 = before_after("Vertica · query 4", VERT, f"{b4:.1f} s", f"{a4:.1f} s", -3.3, -0.4)
    f.play(FadeIn(r4, shift=UP * 0.1), run_time=0.45)
    f.at(tk, "because the generated queries group by customer names")
    why = body("the generated queries group by customer names, not by the keys the projections hold", size=15, color=GRAY_TEXT).move_to([0, -1.6, 0])
    f.play(FadeIn(why), run_time=0.4)

    # the tuned-design runs replayed: Firebolt stalls again
    f.at(tk, "Yet for both, the total barely moved", early=0.3)
    f.play(FadeOut(VGroup(tf_, tv_, r88, r4, why)), run_time=0.4)
    f.head(["Tuned design: ", ("the same stalls.", AMBER)], sub="SF100 · round 1, replayed as recorded")
    d = Dashboard(f, "design", "SF100, tuned design, round 1", bands=("38", "72", "85"), callouts=[
        stopped("design", "38", (640, 17), again=True),
        stopped("design", "85", (760, 52), again=True)])
    d.show()
    # each stop lands on its words and the end state stays up while the totals are spoken (each note must be read)
    t38 = d.start_of("firebolt", "38")
    d.run_to(t38 + 20, f.cue(tk, "Firebolt again stalled"), min_time=1.5)
    d.run_to(d.end_of("firebolt", "38") + 5, f.cue(tk, "Firebolt again stalled on queries thirty-eight", end=True), min_time=1.5)
    d.run_to(d.end_of("firebolt"), f.cue(tk, "until its guard stopped them") + 0.5, min_time=1.0)

    # the totals barely moved
    f.at(tk, "for Vertica, still more than", early=0.8)
    d.hide()
    f.head(["The totals ", ("barely moved.", AMBER)], sub="SF100 · 99 queries, best of 3 rounds")
    ch = Tracks(tracks=("base", "design"), top=0.9, width=5.8, factors=True)
    f.play(ch.show("base"), ch.show("design"), FadeIn(ch.foot), run_time=0.7)
    f.at(tk, "still more than two thousand for Firebolt")
    r = F.total("firebolt", "design") / F.total("vertica", "design")
    big = rich([("Even after tuning, ", WHITE_SOFT), (f"Vertica is still ≥ {r:.1f}× faster.", VERT)], size=26).move_to([0, -2.45, 0])
    note = rich([("Firebolt again ", WHITE_SOFT), ("could not finish queries 38 and 85: it stopped them itself", CORAL)], size=18).move_to([0, -3.05, 0])
    f.play(ch.show_factor("base"), ch.show_factor("design"), FadeIn(big, shift=UP * 0.1), run_time=0.5)
    f.play(FadeIn(note, shift=UP * 0.1), run_time=0.4)
