"""Take 03 - the benchmark: the question; TPC-DS (a retailer's star schema, 24 tables, 99 queries, SF100); one machine,
one database at a time; same queries, answers checked; the power run (99 queries x 3, 900 s per query); then the same
two tuning steps for both; then the hard case for Vertica: one node on one modest machine."""
from kit import *

# TPC-DS: 7 fact tables, 17 dimension tables (owner 2026-12-03: the schema built while it is named, no empty titles)
FACTS = {"store_sales": (-2.9, 0.75), "store_returns": (-2.9, 0.15), "catalog_sales": (0.0, 0.75),
         "catalog_returns": (0.0, 0.15), "inventory": (0.0, -0.45), "web_sales": (2.9, 0.75), "web_returns": (2.9, 0.15)}
# dimension: (x, y, linked to)
DIMS = {"customer": (-2.9, 1.6, "store_sales"), "date_dim": (-0.95, 1.6, "catalog_sales"), "time_dim": (0.95, 1.6, "catalog_sales"),
        "item": (2.9, 1.6, "web_sales"), "promotion": (5.3, 1.6, "web_sales"),
        "customer_address": (-5.45, 1.6, "customer"), "customer_demographics": (-5.45, 1.0, "customer"),
        "household_demographics": (-5.45, 0.4, "customer"), "income_band": (-5.45, -0.2, "household_demographics"),
        "store": (-4.3, -0.85, "store_returns"), "reason": (-2.5, -0.85, "store_returns"),
        "warehouse": (-1.3, -1.05, "inventory"), "ship_mode": (1.3, -1.05, "inventory"),
        "call_center": (2.6, -0.65, "catalog_returns"), "catalog_page": (-1.65, -0.45, "catalog_returns"),
        "web_site": (5.3, 0.95, "web_sales"), "web_page": (5.3, 0.15, "web_returns")}
CLASSES = ("reporting", "ad hoc", "iterative OLAP", "data mining")


def solid(c):
    """A chip with an opaque fill (its colour at 14 % over the ground), so lines behind it stop at its edge."""
    c[0].set_fill(interpolate_color(ManimColor(BG), ManimColor(c[0].get_stroke_color()), 0.14), 1)
    return c


def _icon(kind: str, color: str):
    """Store, catalog, web: a small drawn icon."""
    if kind == "store":
        roof = Polygon([-0.4, 0.1, 0], [0, 0.4, 0], [0.4, 0.1, 0]).set_stroke(color, 2)
        wall = Rectangle(width=0.62, height=0.42).set_stroke(color, 2).move_to([0, -0.12, 0])
        door = Rectangle(width=0.16, height=0.24).set_stroke(color, 1.6).move_to([0, -0.21, 0])
        return VGroup(roof, wall, door)
    if kind == "catalog":
        pg = VGroup(*[Rectangle(width=0.36, height=0.5).set_stroke(color, 2) for _ in range(2)]).arrange(RIGHT, buff=0.02)
        ln = VGroup(*[Line([-0.12, y, 0], [0.12, y, 0]).set_stroke(color, 1.2) for y in (0.12, 0.0, -0.12)])
        return VGroup(pg, ln.copy().move_to(pg[0]), ln.copy().move_to(pg[1]))
    c = Circle(radius=0.3).set_stroke(color, 2)
    return VGroup(c, Ellipse(width=0.26, height=0.6).set_stroke(color, 1.4), Line([-0.3, 0, 0], [0.3, 0, 0]).set_stroke(color, 1.4))


def _question(f, tk):
    """The question, drawn: 99 queries per system -> one total -> out of the box vs expert-tuned (values to come)."""
    f.head(["Which system answers ", ("the whole workload", AMBER), " better?"],
           sub="and what does each gain when an expert tunes it?")
    cols = {}
    for name, col, x in (("Vertica", VERT, -3.4), ("Firebolt", FB, 3.4)):
        hd = caps(name, size=15, color=col, spacing=0.22).move_to([x, 1.6, 0])
        grid = VGroup(*[Square(0.2).set_stroke(col, 1, 0.7).set_fill(col, 0.0) for _ in range(99)]
                      ).arrange_in_grid(rows=9, cols=11, buff=0.065).move_to([x, 0.05, 0])
        lab = caps("99 queries · Q1 – Q99", size=10, color=GRAY_TEXT, spacing=0.2).next_to(grid, DOWN, buff=0.2)
        cols[name] = (hd, grid, lab, col, x)
    f.at(tk, "which system answers")
    f.play(*[FadeIn(c[0]) for c in cols.values()],
           *[LaggedStart(*[t.animate.set_fill(c[3], 0.75) for t in c[1]], lag_ratio=0.012) for c in cols.values()],
           *[FadeIn(c[2]) for c in cols.values()], run_time=1.0)
    f.at(tk, "a full analytic workload")
    rng = np.random.default_rng(3)
    pick = rng.choice(99, 7, replace=False)
    f.play(*[Indicate(c[1][int(i)], color=WHITE_SOFT, scale_factor=1.6) for c in cols.values() for i in pick], run_time=0.5)
    # all 99 merge into one bar per system: the whole workload is judged, not a few chosen queries
    W, BY = 4.4, 0.55
    bars, tuned, labs, vals = {}, {}, VGroup(), VGroup()
    for name, (hd, grid, lab, col, x) in cols.items():
        b = Rectangle(width=W, height=0.42).set_fill(col, 0.85).set_stroke(width=0).move_to([x, BY, 0])
        bars[name] = b
    tot_labs = VGroup(*[caps("total runtime · all 99 queries", size=10, color=GRAY_TEXT, spacing=0.2)
                        .next_to(bars[n], UP, buff=0.12).align_to(bars[n], LEFT) for n in cols])
    qv = VGroup(*[num("? s", size=20, color=WHITE_SOFT).next_to(bars[n], RIGHT, buff=0.15) for n in cols])
    f.play(*[ReplacementTransform(c[1], bars[n]) for n, c in cols.items()], *[FadeOut(c[2]) for c in cols.values()],
           FadeIn(tot_labs), run_time=0.8)
    f.play(FadeIn(qv), run_time=0.3)
    # each total splits: out of the box (grey) and expert-tuned (the system's colour, shorter); the gain still unknown
    f.at(tk, "what does each gain")
    anims, extra = [], VGroup()
    for i, (name, (hd, grid, lab, col, x)) in enumerate(cols.items()):
        b = bars[name]
        t = b.copy()
        tuned[name] = t
        new_b = b.copy().set_fill(GRAY_TEXT, 0.55)
        new_t = Rectangle(width=W * 0.6, height=0.42).set_fill(col, 0.85).set_stroke(width=0).move_to([x - W / 2, BY - 0.95, 0], aligned_edge=LEFT)
        l1 = caps("out of the box", size=10, color=GRAY_TEXT, spacing=0.2).next_to(b, UP, buff=0.12).align_to(b, LEFT)
        l2 = caps("expert-tuned", size=10, color=col, spacing=0.2).next_to(new_t, UP, buff=0.12).align_to(new_t, LEFT)
        v2 = num("? s", size=20, color=WHITE_SOFT).next_to(new_t, RIGHT, buff=0.15)
        anims += [Transform(b, new_b), Transform(t, new_t), FadeTransform(tot_labs[i], l1), FadeIn(l2), FadeIn(v2)]
        arr = Arrow([x + W / 2 - 0.15, BY - 0.22, 0], [x - W / 2 + W * 0.6 + 0.05, BY - 0.8, 0], buff=0.02, stroke_width=2.2,
                    max_tip_length_to_length_ratio=0.2).set_color(AMBER)
        g = num("−?%", size=18, color=AMBER).next_to(arr.get_center(), RIGHT, buff=0.25).shift(DOWN * 0.05)
        extra.add(VGroup(arr, g))
    f.add(*tuned.values())
    f.play(*anims, run_time=0.8)
    f.at(tk, "expert tuning", early=0.2)
    f.play(*[GrowArrow(e[0]) for e in extra], *[FadeIn(e[1]) for e in extra], run_time=0.5)


def _tpcds(f, tk):
    f.head(["TPC-DS: ", ("a retailer's data warehouse.", AMBER)],
           sub="the industry's decision-support benchmark · vendor-neutral, published by the TPC")
    # 1  one retailer, three sales channels
    xs = (-2.9, 0.0, 2.9)
    chans = VGroup()
    for k, x in zip(("store", "catalog", "web"), xs):
        chans.add(VGroup(_icon(k, AMBER), body(k.capitalize(), size=17, color=WHITE_SOFT)).arrange(DOWN, buff=0.15).move_to([x, 0.45, 0]))
    ccap = caps("one retailer, three sales channels", size=11, color=GRAY_TEXT, spacing=0.2).move_to([0, -0.75, 0])
    f.play(LaggedStart(*[FadeIn(c, shift=RIGHT * 0.4) for c in chans], lag_ratio=0.2), FadeIn(ccap), run_time=0.8)

    # 2  each channel becomes two fact tables, plus inventory: 7 fact tables
    f.at(tk, "decision-support benchmark")
    facts = {n: solid(chip(n, AMBER, 13)).move_to([x, y, 0]) for n, (x, y) in FACTS.items()}
    pairs = [("store_sales", "store_returns"), ("catalog_sales", "catalog_returns"), ("web_sales", "web_returns")]
    cnt = caps("7 fact tables", size=11, color=AMBER, spacing=0.2).move_to([0, -1.75, 0])
    f.play(*[ReplacementTransform(c, VGroup(facts[a], facts[b])) for c, (a, b) in zip(chans, pairs)],
           FadeOut(ccap), run_time=0.7)
    f.play(FadeIn(facts["inventory"], shift=UP * 0.1), FadeIn(cnt), run_time=0.4)

    # 3  the dimension tables fan out and link up: a snowflake schema
    f.at(tk, "a retailer's data warehouse")
    pos = {**{n: facts[n] for n in FACTS}}
    dims = {}
    for n, (x, y, _) in DIMS.items():
        dims[n] = solid(chip(n, GRAY_TEXT, 11)).move_to([x, y, 0])
        pos[n] = dims[n]
    links = VGroup()
    for n, (x, y, to) in DIMS.items():
        a, b = dims[n][0], pos[to][0]
        links.add(Line(a.get_center(), b.get_center()).set_stroke(GRAY_DIM, 1, 0.7))
    cnt2 = caps("7 fact + 17 dimension tables · a snowflake schema", size=11, color=AMBER, spacing=0.2).move_to([0, -1.75, 0])
    f.play(Create(links, lag_ratio=0.02), LaggedStart(*[FadeIn(d, scale=0.8) for d in dims.values()], lag_ratio=0.03),
           ReplacementTransform(cnt, cnt2), run_time=1.0)
    f.bring_to_back(links)

    # 4  99 queries, in four classes
    f.at(tk, "with ninety-nine queries")
    f.sub("24 tables · 99 queries · 4 query classes")
    PX = (-4.2, -2.75, -1.3, 0.15)
    piles = VGroup()
    for i in range(99):                        # 99 query cards, dealt into four piles (the TPC-DS query classes)
        k, lvl = i % 4, i // 4
        piles.add(RoundedRectangle(corner_radius=0.015, width=0.85, height=0.03).set_stroke(AMBER, 0.6, 0.9).set_fill(AMBER, 0.35)
                  .move_to([PX[k], -2.72 + 0.041 * lvl, 0]))
    plabs = VGroup(*[caps(c, size=9, color=GRAY_TEXT, spacing=0.18).move_to([x, -2.98, 0]) for c, x in zip(CLASSES, PX)])
    qcap = caps("99 queries · 4 classes", size=11, color=AMBER, spacing=0.2).move_to([np.mean(PX), -1.55, 0])
    f.play(FadeOut(cnt2), FadeIn(qcap), LaggedStart(*[FadeIn(p, shift=DOWN * 0.4) for p in piles], lag_ratio=0.008), FadeIn(plabs), run_time=0.9)

    # 5  the scale factor: same queries, any data size
    f.at(tk, "about a hundred gigabytes")
    DX, DY, R = 3.9, -2.75, 0.75
    arc = Arc(radius=R, start_angle=PI, angle=-PI).set_stroke(GRAY_DIM, 2).move_arc_center_to([DX, DY, 0])
    marks = ("SF1", "SF10", "SF100", "SF1000")
    angs = [PI - j * PI / 3 for j in range(4)]
    ticks = VGroup(*[caps(m, size=9, color=GRAY_TEXT, spacing=0.12).move_to([DX + (R + 0.32) * np.cos(a), DY + (R + 0.2) * np.sin(a), 0])
                     for m, a in zip(marks, angs)])
    ang = ValueTracker(PI)
    needle = always_redraw(lambda: Line([DX, DY, 0], [DX + (R - 0.1) * np.cos(ang.get_value()), DY + (R - 0.1) * np.sin(ang.get_value()), 0])
                           .set_stroke(AMBER, 3))
    hub = Dot([DX, DY, 0], radius=0.06, color=AMBER)
    scap = caps("same queries, any data size", size=10, color=GRAY_TEXT, spacing=0.18).move_to([DX + 2.15, DY + 0.25, 0])
    f.play(Create(arc), FadeIn(ticks), FadeIn(needle), FadeIn(hub), FadeIn(scap), run_time=0.4)
    fg = VGroup(*facts.values())
    f.play(ang.animate.set_value(angs[2]), fg.animate.scale(1.08), rate_func=EASE_OUT, run_time=1.0)
    this = caps("this test", size=9, color=AMBER, spacing=0.15).next_to(ticks[2], UP, buff=0.08)
    f.play(ticks[2].animate.set_color(AMBER), FadeIn(this), run_time=0.3)
    f.at(tk, "nearly a billion rows")
    f.sub("scale factor 100 · 102 GB of flat files · nearly one billion rows")


def build(f, tk):
    _question(f, tk)
    f.at(tk, "The workload is TPC-DS", early=0.3)
    f.clear_stage(run_time=0.4)
    _tpcds(f, tk)

    # one machine, one database at a time
    f.at(tk, "Each system ran alone on the same machine", early=0.5)
    f.clear_stage(run_time=0.4)
    f.head(["One machine, ", ("one database at a time.", AMBER)])
    lap = card(6.0, 2.3, GRAY_TEXT).move_to([0, 0.15, 0])
    specs = VGroup(*[chip(t, GRAY_TEXT, 15, "sans") for t in ("22 threads", "64 GB memory", "NVMe SSD")]).arrange(RIGHT, buff=0.25)
    specs.move_to(lap.get_center() + DOWN * 0.65)
    vt = engine_card("Vertica", VERT, w=2.2, h=0.85, size=20).move_to(lap.get_center() + UP * 0.35 + LEFT * 1.35)
    fb = engine_card("Firebolt", FB, w=2.2, h=0.85, size=20).move_to(lap.get_center() + UP * 0.35 + RIGHT * 1.35)
    f.play(FadeIn(lap), FadeIn(specs), FadeIn(vt), FadeIn(fb.set_opacity(0.25)), run_time=0.5)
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
