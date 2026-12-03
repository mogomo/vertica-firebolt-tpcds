"""Take 03 - the benchmark: the question; TPC-DS (a retailer's star schema, 24 tables, 99 queries, SF100); one machine,
one database at a time; same queries, answers checked; the power run (99 queries x 3, 900 s per query); then the same
two tuning steps for both; then the hard case for Vertica: one node on one modest machine."""
from kit import *

DIMS = ["date_dim", "item", "customer", "store", "promotion", "warehouse", "call_center", "web_site"]


def build(f, tk):
    f.head(["Which system answers ", ("the whole workload", AMBER), " better?"],
           sub="and what does each gain when an expert tunes it?")

    f.at(tk, "The workload is TPC-DS", early=0.3)
    f.clear_stage(run_time=0.4)
    f.head(["TPC-DS: ", ("a retailer's data warehouse.", AMBER)], sub="the industry's decision-support benchmark")
    facts = VGroup(*[engine_card(n, AMBER, w=2.6, h=0.85, size=18) for n in ("store_sales", "catalog_sales", "web_sales")]
                   ).arrange(RIGHT, buff=0.6).move_to([0, 0.1, 0])
    dims = VGroup(*[chip(n, GRAY_TEXT, 14) for n in DIMS])
    for k, d in enumerate(dims):
        ang = PI * (0.92 - k * 0.12) if k < 4 else PI * (-0.08 - (k - 4) * 0.28)
        d.move_to([5.4 * np.cos(ang) * (0.95 if k < 4 else 0.8), 0.1 + 1.65 * np.sin(ang), 0])
    links = VGroup(*[Line(d.get_center(), facts[min(2, max(0, int((d.get_x() + 4) / 2.9)))].get_center()).set_stroke(GRAY_DIM, 1, 0.5)
                     for d in dims])
    f.at(tk, "a retailer's data warehouse")
    f.play(LaggedStart(*[FadeIn(c, shift=UP * 0.1) for c in facts], lag_ratio=0.2), run_time=0.7)
    self_links = links.copy()
    f.play(Create(self_links, lag_ratio=0.05), LaggedStart(*[FadeIn(d) for d in dims], lag_ratio=0.05), run_time=0.8)
    f.bring_to_front(facts)
    f.at(tk, "with ninety-nine queries")
    f.sub("24 tables · 99 queries")
    f.at(tk, "about a hundred gigabytes")
    f.sub("scale factor 100 · 102 GB of flat files · nearly one billion rows")

    # one machine, one database at a time
    f.at(tk, "Each system ran alone on the same machine", early=0.3)
    f.clear_stage(run_time=0.4)
    f.head(["One machine, ", ("one database at a time.", AMBER)])
    lap = card(6.0, 2.3, GRAY_TEXT).move_to([0, 0.15, 0])
    specs = VGroup(*[chip(t, GRAY_TEXT, 15, "sans") for t in ("22 threads", "64 GB memory", "NVMe SSD")]).arrange(RIGHT, buff=0.25)
    specs.move_to(lap.get_center() + DOWN * 0.65)
    vt = engine_card("Vertica", VERT, w=2.2, h=0.85, size=20).move_to(lap.get_center() + UP * 0.35 + LEFT * 1.35)
    fb = engine_card("Firebolt", FB, w=2.2, h=0.85, size=20).move_to(lap.get_center() + UP * 0.35 + RIGHT * 1.35)
    f.play(FadeIn(lap), FadeIn(specs), run_time=0.5)
    f.play(FadeIn(vt), FadeIn(fb.set_opacity(0.25)), run_time=0.4)
    f.at(tk, "alone on the same machine")
    f.play(vt.animate.set_opacity(0.25), fb.animate.set_opacity(1), run_time=0.5)
    f.play(vt.animate.set_opacity(1), fb.animate.set_opacity(0.25), run_time=0.5)
    f.at(tk, "about forty gigabytes of memory")
    full = 6.0
    frame = Rectangle(width=full, height=0.32).set_stroke(GRAY_DIM, 1.2).move_to([0, -1.75, 0])
    used = Rectangle(width=full * 40 / 64, height=0.32).set_fill(AMBER, 0.5).set_stroke(AMBER, 1).move_to(frame, aligned_edge=LEFT)
    mt = body("about 40 GB of the 64 GB · all 22 threads · for each system", size=15, color=AMBER).next_to(frame, DOWN, buff=0.15)
    f.play(Create(frame), GrowFromEdge(used, LEFT), FadeIn(mt), fb.animate.set_opacity(1), run_time=0.6)

    # the power run
    f.at(tk, "It ran the ninety-nine queries in a row", early=0.3)
    f.clear_stage(run_time=0.4)
    f.head(["The power run: ", ("99 queries in a row, three times.", AMBER)], sub="the best round counts · 900 s limit per query, the same for both")
    rows = VGroup()
    for r in range(3):
        row = VGroup(*[RoundedRectangle(corner_radius=0.02, width=0.085, height=0.42).set_stroke(GRAY_DIM, 0.8).set_fill(BG, 1)
                       for _ in range(99)]).arrange(RIGHT, buff=0.025)
        lab = caps(f"round {r + 1}", size=10, color=GRAY_TEXT, spacing=0.2).next_to(row, LEFT, buff=0.25)
        rows.add(VGroup(lab, row))
    rows.arrange(DOWN, buff=0.35).move_to([0, -0.2, 0])
    f.play(FadeIn(rows), run_time=0.4)
    f.at(tk, "three times")
    f.play(LaggedStart(*[LaggedStart(*[t.animate.set_fill(AMBER, 0.75).set_stroke(AMBER, 0.8) for t in r[1]], lag_ratio=0.01)
                         for r in rows], lag_ratio=0.5), run_time=1.6)
    f.at(tk, "at most nine hundred seconds per query")
    clk = VGroup(icon_clock(CORAL, 0.45), num("900 s per query", size=22, color=CORAL)).arrange(RIGHT, buff=0.2).move_to([0, -2.15, 0])
    f.play(FadeIn(clk, shift=UP * 0.1), run_time=0.4)
    f.at(tk, "the answers were compared row by row")
    ok = VGroup(check(0.3, OS), body("same answers, compared row by row at SF1, SF10 and SF100", size=16, color=WHITE_SOFT)
                ).arrange(RIGHT, buff=0.2).move_to([0, -2.95, 0])
    f.play(FadeIn(ok, shift=UP * 0.1), run_time=0.4)

    # two tuning steps
    f.at(tk, "Then each was tuned for the queries it lost", early=0.3)
    f.clear_stage(run_time=0.4)
    f.head(["Then tuned: ", ("the same two steps for both.", AMBER)])
    steps = VGroup()
    for i, (t, v, fb_) in enumerate((("1  tuned design, same queries", "projections, live aggregate projections", "aggregating indexes"),
                                     ("2  rewritten queries", "same answers", "same answers"))):
        hd = bold(t, size=22, color=WHITE_SOFT)
        a = pill(v, VERT, size=10)
        b = pill(fb_, FB, size=10)
        steps.add(VGroup(hd, VGroup(a, b).arrange(RIGHT, buff=0.3)).arrange(DOWN, buff=0.22, aligned_edge=LEFT))
    steps.arrange(DOWN, buff=0.6, aligned_edge=LEFT).move_to([0, -0.2, 0])
    f.play(FadeIn(steps[0], shift=UP * 0.1), run_time=0.5)
    f.at(tk, "in the same two steps")
    f.play(FadeIn(steps[1], shift=UP * 0.1), run_time=0.5)

    # the hard case for Vertica: one node, one modest machine
    f.at(tk, "We made it hard for Vertica on purpose", early=0.3)
    f.clear_stage(run_time=0.4)
    f.head(["The hard case for Vertica: ", ("one node.", AMBER)], sub="built to scale out · here on one modest machine")
    one = engine_card("Vertica · node 1", VERT, w=2.5, h=0.9, size=18)
    more = VGroup(*[DashedVMobject(RoundedRectangle(corner_radius=0.12, width=2.5, height=0.9), num_dashes=40).set_stroke(GRAY_DIM, 1.2, 0.8)
                    for _ in range(3)])
    row = VGroup(one, *more).arrange(RIGHT, buff=0.35).move_to([0, 0.2, 0])
    tag = body("more nodes: faster", size=16, color=GRAY_TEXT).next_to(more, DOWN, buff=0.25)
    f.play(FadeIn(one, shift=UP * 0.1), run_time=0.5)
    f.at(tk, "and each node adds speed")
    f.play(LaggedStart(*[Create(m) for m in more], lag_ratio=0.25), FadeIn(tag), run_time=0.8)
    f.at(tk, "Here it ran as one node")
    f.play(FadeOut(more), FadeOut(tag), one.animate.move_to([0, 0.2, 0]), run_time=0.7)
    f.at(tk, "If it leads here")
    mn = body("minimum hardware · minimum numbers for Vertica", size=20, color=AMBER).move_to([0, -1.5, 0])
    f.play(FadeIn(mn, shift=UP * 0.1), run_time=0.45)
