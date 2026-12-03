"""Take 02 - Vertica: columnar, massively parallel SQL; projections (sorted copies, the optimizer picks one); the
Database Designer; live aggregate projections; encodings; resource pools; in-database analytics; Enterprise and Eon
mode (nodes, depots, communal storage); one node in this test."""
from kit import *

KW = VIOLET
SHARD = [VIOLET, TEAL, VERT]


def depot(shard: str, w: float = 0.92, h: float = 0.8) -> VGroup:
    rx, ry = w / 2, 0.11
    top = Ellipse(width=w, height=2 * ry).shift(UP * h / 2)
    left = Line([-rx, h / 2, 0], [-rx, -h / 2, 0])
    right = Line([rx, h / 2, 0], [rx, -h / 2, 0])
    bot = Arc(radius=1, start_angle=PI, angle=PI).stretch(rx, 0, about_point=ORIGIN).stretch(ry, 1, about_point=ORIGIN).shift(DOWN * h / 2)
    shell = VGroup(top, left, right, bot).set_stroke(GRAY_TEXT, 1.5).set_fill(opacity=0)
    lab = caps("depot", size=8.5, color=GRAY_TEXT, spacing=0.2).move_to(UP * (h / 2 - 0.2))
    sh = Sector(radius=0.2, angle=TAU / 3, start_angle=PI / 2).set_fill(shard, 0.9).set_stroke(width=0).move_to(DOWN * 0.1)
    return VGroup(shell, lab, sh)


def vnode(i: int, inner: Mobject) -> VGroup:
    c = card(1.55, 2.0, VERT, radius=0.1)
    t = bold(f"Node {i}", size=17).move_to(c.get_center() + UP * 0.72)
    inner.move_to(c.get_center() + DOWN * 0.1)
    g = VGroup(c, t, inner)
    g.card = c
    return g


def communal(y: float) -> VGroup:
    w_top, w_bot, h = 3.0, 2.4, 1.0
    top = Ellipse(width=w_top, height=0.38).set_stroke(VERT, 1.6).set_fill(BG, 1)
    side = VMobject().set_points_as_corners([[-w_top / 2, 0, 0], [-w_bot / 2, -h, 0]])
    side2 = VMobject().set_points_as_corners([[w_top / 2, 0, 0], [w_bot / 2, -h, 0]])
    bot = Arc(radius=1, start_angle=PI, angle=PI).stretch(w_bot / 2, 0, about_point=ORIGIN).stretch(0.15, 1, about_point=ORIGIN).shift(DOWN * h)
    shell = VGroup(side, side2, bot).set_stroke(VERT, 1.6)
    pie = VGroup(*[Sector(radius=0.3, angle=TAU / 3, start_angle=PI / 2 + k * TAU / 3).set_fill(SHARD[k], 0.9)
                   .set_stroke(BG, 1.5) for k in range(3)]).move_to([-0.6, -h / 2, 0])
    lab = VGroup(bold("Communal", size=15), bold("storage", size=15)).arrange(DOWN, buff=0.04, aligned_edge=LEFT).next_to(pie, RIGHT, buff=0.2)
    g = VGroup(shell, top, pie, lab).shift(UP * y)
    g.top = top
    return g


def build(f, tk):
    f.head(["Vertica: ", ("columnar, massively parallel SQL.", VERT)])
    nodes = VGroup(*[vnode(i + 1, icon_columns(VERT, 0.55)) for i in range(3)]).arrange(RIGHT, buff=0.5).move_to([0, 0.15, 0])
    f.play(LaggedStart(*[FadeIn(n, shift=DOWN * 0.15) for n in nodes], lag_ratio=0.15), run_time=0.8)
    ops = VGroup(*[chip(t, VERT, 17, "sans") for t in ("scans", "joins", "aggregations")]).arrange(RIGHT, buff=0.35).move_to([0, -2.1, 0])
    for phrase, c in zip(("large scans", "joins", "aggregations"), ops):
        f.at(tk, phrase)
        f.play(FadeIn(c, shift=UP * 0.1), run_time=0.3)
    f.at(tk, "spread over many nodes")
    f.sub("billions of rows · spread over many nodes")

    # projections
    f.at(tk, "Vertica stores data as projections", early=0.3)
    f.clear_stage(run_time=0.4)
    f.head(["Data stored as ", ("projections.", VERT)], sub="sorted, encoded and compressed copies of a table")
    tab = engine_card("store_sales", GRAY_TEXT, w=2.8, h=1.1, sub="table", size=20).move_to([-4.6, 0.2, 0])
    projs = VGroup(*[engine_card(n, VERT, w=3.0, h=0.9, sub=s, size=17) for n, s in
                     (("projection 1", "sorted by date"), ("projection 2", "sorted by store"), ("projection 3", "sorted by customer"))]
                   ).arrange(DOWN, buff=0.3).move_to([0.6, 0.2, 0])
    f.play(FadeIn(tab), run_time=0.4)
    f.at(tk, "One table can have several projections")
    f.play(LaggedStart(*[TransformFromCopy(tab.card, p.card) for p in projs], lag_ratio=0.2),
           LaggedStart(*[FadeIn(p.label) for p in projs], lag_ratio=0.2), *[FadeIn(p[1][1]) for p in projs], run_time=0.9)
    f.at(tk, "the optimizer picks the one")
    q = code_card([["sales of one week"]], label="QUERY", color=GRAY_TEXT, size=14).move_to([5.0, 0.2, 0])
    f.play(FadeIn(q, shift=LEFT * 0.1), run_time=0.35)
    arr = Arrow(q.card.box.get_left(), projs[0].card.box.get_right(), buff=0.1, stroke_width=2.4,
                max_tip_length_to_length_ratio=0.15).set_color(VERT)
    f.play(GrowArrow(arr), projs[0].card.box.animate.set_stroke(VERT, 2.6, 1).set_fill(VERT, 0.15),
           *[p.animate.set_opacity(0.35) for p in projs[1:]], run_time=0.5)
    f.at(tk, "The Database Designer builds them")
    dbd = node("Database Designer", VERT, w=3.0, h=1.0, size=17, sub="queries + a data sample").move_to([0.6, -2.55, 0])
    f.play(FadeIn(dbd, shift=UP * 0.1), run_time=0.45)

    # live aggregate projections
    f.at(tk, "Live aggregate projections keep totals", early=0.3)
    f.clear_stage(run_time=0.4)
    f.head(["Live aggregate projections: ", ("totals kept ready.", VERT)], sub="updated with every load")
    code = code_card([[("CREATE PROJECTION", KW), " ss_lap_cust_day ", ("AS SELECT", KW)],
                      ["  ss_customer_sk, ss_sold_date_sk, ", ("SUM", KW), "(ss_ext_list_price - ss_ext_discount_amt)"],
                      [("FROM", KW), " store_sales ", ("GROUP BY", KW), " ss_customer_sk, ss_sold_date_sk;"]],
                     label="PROJECTION", color=VERT, size=15).move_to([0, 0.6, 0])
    f.play(FadeIn(code, shift=UP * 0.1), run_time=0.5)
    f.at(tk, "Vertica's counterpart to Firebolt's aggregating indexes")
    cp = VGroup(pill("Vertica · live aggregate projection", VERT, size=11), body("↔", size=26, color=GRAY_TEXT),
                pill("Firebolt · aggregating index", FB, size=11)).arrange(RIGHT, buff=0.3).move_to([0, -1.2, 0])
    f.play(FadeIn(cp, shift=UP * 0.1), run_time=0.5)

    # encodings, pools, analytics
    f.at(tk, "Each column gets an encoding", early=0.3)
    f.clear_stage(run_time=0.4)
    f.head(["Encodings, ", ("resource pools, analytics.", VERT)])
    vals = VGroup(*[chip(v, GRAY_TEXT, 15) for v in ("2000", "2000", "2000", "2000", "2001", "2001")]).arrange(DOWN, buff=0.08).move_to([-4.6, 0.0, 0])
    colcap = caps("a sorted column", size=10, color=GRAY_TEXT, spacing=0.2).next_to(vals, UP, buff=0.2)
    f.play(FadeIn(vals), FadeIn(colcap), run_time=0.4)
    rle = VGroup(chip("2000 × 4", VERT, 16), chip("2001 × 2", VERT, 16)).arrange(DOWN, buff=0.12).move_to(vals)
    f.at(tk, "so a query reads fewer bytes")
    f.play(ReplacementTransform(vals, rle), colcap.animate.become(caps("run-length encoded", size=10, color=VERT, spacing=0.2).move_to(colcap)), run_time=0.7)
    f.at(tk, "Resource pools divide memory")
    full = 5.0
    frame = Rectangle(width=full, height=0.42).set_stroke(GRAY_DIM, 1.2).move_to([0.9, 0.3, 0])
    pool = Rectangle(width=full * 0.65, height=0.42).set_fill(VERT, 0.55).set_stroke(VERT, 1.2).move_to(frame, aligned_edge=LEFT)
    mlab = caps("memory", size=10, color=GRAY_TEXT, spacing=0.2).next_to(frame, UP, buff=0.15).align_to(frame, LEFT)
    f.play(Create(frame), FadeIn(mlab), run_time=0.4)
    f.at(tk, "gave the benchmark about two thirds")
    plab = body("benchmark pool · 65%", size=15, color=VERT).next_to(pool, DOWN, buff=0.15).align_to(pool, LEFT)
    f.play(GrowFromEdge(pool, LEFT), FadeIn(plab), run_time=0.6)
    f.at(tk, "machine learning")
    an = VGroup(*[chip(t, VERT, 16, "sans") for t in ("machine learning", "time series", "geospatial")]).arrange(RIGHT, buff=0.3).move_to([0.9, -1.8, 0])
    f.play(LaggedStart(*[FadeIn(c, shift=UP * 0.1) for c in an], lag_ratio=0.25), run_time=0.9)
    f.at(tk, "in SQL, next to the data")
    f.play(FadeIn(caps("in SQL, inside the database", size=11, color=GRAY_TEXT, spacing=0.2).next_to(an, DOWN, buff=0.25)), run_time=0.4)

    # Enterprise and Eon mode
    f.at(tk, "Vertica runs with storage on each node", early=0.3)
    f.clear_stage(run_time=0.4)
    f.head(["Enterprise mode ", ("and Eon mode.", VERT)])
    ent = VGroup(*[vnode(i + 1, icon_db(VERT, 0.45)) for i in range(3)]).arrange(RIGHT, buff=0.18).scale(0.85).move_to([-3.6, 0.3, 0])
    ent_lab = caps("Enterprise · storage on each node", size=11, color=VERT, spacing=0.2).next_to(ent, DOWN, buff=0.3)
    f.play(FadeIn(ent, shift=UP * 0.1), FadeIn(ent_lab), run_time=0.6)
    f.at(tk, "or in Eon mode")
    eon = VGroup(*[vnode(i + 4, depot(SHARD[i])) for i in range(3)]).arrange(RIGHT, buff=0.18).scale(0.85).move_to([3.6, 0.9, 0])
    com = communal(-1.0).scale(0.85).move_to([3.6, -1.6, 0])
    links = VGroup(*[Line(n.card.box.get_bottom(), com.top.get_top() + RIGHT * (k - 1) * 0.8).set_stroke(GRAY_TEXT, 1.2, 0.7)
                     for k, n in enumerate(eon)])
    eon_lab = caps("Eon · shared storage, separate compute", size=11, color=VERT, spacing=0.2).next_to(com, DOWN, buff=0.25)
    f.play(FadeIn(eon, shift=UP * 0.1), FadeIn(com), Create(links), FadeIn(eon_lab), run_time=0.8)
    f.at(tk, "it ran as a single node")
    one = SurroundingRectangle(ent[0], color=AMBER, buff=0.12, corner_radius=0.1).set_stroke(width=2)
    t1 = caps("this test: one node", size=11, color=AMBER, spacing=0.2).next_to(one, UP, buff=0.15)
    f.play(Create(one), FadeIn(t1), *[m.animate.set_opacity(0.3) for m in (*ent[1:], eon, com, links)], run_time=0.6)
