"""Take 06 - why, from the query profiles: Firebolt loses on planning (query 85: customer_demographics joined with
itself, about 27 billion rows) and on very large sets (query 38 spills); Vertica loses on hash aggregations that spill,
grouping by wide text columns, and date-range queries reading every row (the designed projection sorted by store)."""
from kit import *
import facts as F

KW = VIOLET


def build(f, tk):
    f.head(["The profiles show ", ("why.", AMBER)])
    lh = caps("Where Firebolt loses time", size=13, color=FB, spacing=0.22).move_to([-3.6, 2.0, 0])
    rh = caps("Where Vertica loses time", size=13, color=VERT, spacing=0.22).move_to([3.6, 2.0, 0])
    sep = DashedLine([0, 1.95, 0], [0, -3.2, 0], dash_length=0.08).set_stroke(GRAY_DIM, 1, 0.6)
    f.play(FadeIn(lh), Create(sep), run_time=0.4)

    # query 85: a self-join of customer_demographics before the filtering join
    f.at(tk, "For query eighty-five")
    a = engine_card("customer_demographics", FB, w=2.9, h=0.7, size=14).move_to([-5.1, 0.75, 0])
    b = engine_card("customer_demographics", FB, w=2.9, h=0.7, size=14).move_to([-2.1, 0.75, 0])
    j = VGroup(RoundedRectangle(corner_radius=0.1, width=0.95, height=0.42).set_stroke(FB, 1.6), caps("join", size=11, color=FB, spacing=0.2)).move_to([-3.6, -0.15, 0])
    la = Line(a.card.box.get_bottom(), j.get_top() + LEFT * 0.1).set_stroke(FB, 1.2, 0.8)
    lb = Line(b.card.box.get_bottom(), j.get_top() + RIGHT * 0.1).set_stroke(FB, 1.2, 0.8)
    cap = caps("query 85 · joined with itself first", size=10, color=GRAY_TEXT, spacing=0.2).move_to([-3.6, 1.5, 0])
    f.play(FadeIn(a), FadeIn(b), FadeIn(cap), run_time=0.4)
    f.at(tk, "before the join that filters it")
    f.play(Create(la), Create(lb), FadeIn(j), run_time=0.4)
    rows = ValueTracker(0)
    cnt = always_redraw(lambda: num(f"{rows.get_value():,.0f} rows", size=22, color=CORAL).move_to([-3.6, -0.8, 0]))
    f.add(cnt)
    f.at(tk, "about twenty-seven billion rows")
    f.play(rows.animate.set_value(27_000_000_000), run_time=1.2, rate_func=EASE_OUT)

    f.at(tk, "For query thirty-eight")
    sets = VGroup(*[chip(f"distinct names, dates · {c}", FB, 12, "sans") for c in ("store", "catalog", "web")]).arrange(DOWN, buff=0.1)
    sets.move_to([-4.3, -2.1, 0])
    mem = Rectangle(width=1.4, height=1.1).set_stroke(GRAY_TEXT, 1.2).move_to([-1.75, -2.1, 0])
    memlab = caps("memory", size=9, color=GRAY_TEXT, spacing=0.2).next_to(mem, UP, buff=0.1)
    f.play(FadeIn(sets, shift=RIGHT * 0.1), Create(mem), FadeIn(memlab), run_time=0.5)
    f.at(tk, "do not fit in memory")
    fill = Rectangle(width=1.4, height=1.1).set_fill(FB, 0.5).set_stroke(width=0).move_to(mem)
    spill = body(f"spilled to disk: {F.spilled_gb('base')['38']:.0f} GB", size=14, color=CORAL).next_to(mem, DOWN, buff=0.15)
    f.play(GrowFromEdge(fill, DOWN), run_time=0.5)
    f.play(FadeIn(spill, shift=DOWN * 0.1), Wiggle(mem, scale_value=1.05), run_time=0.6)

    # Vertica
    f.at(tk, "Vertica loses time in large aggregations")
    f.play(FadeIn(rh), run_time=0.3)
    prof = code_card([[("GROUP BY HASH", KW), " · tens of millions of groups"],
                      [("SPILLED", CORAL), " to disk"]], label="QUERY 4 · PROFILE", color=VERT, size=14)
    prof.next_to(rh, DOWN, buff=0.25)
    f.play(FadeIn(prof, shift=UP * 0.1), run_time=0.45)
    f.at(tk, "in grouping by wide text columns")
    cols = VGroup(*[chip(c, VERT, 11) for c in ("c_customer_id", "c_first_name", "c_last_name", "c_preferred_cust_flag",
                                                  "c_birth_country", "c_login", "c_email_address")])
    # rows of chips with clear gaps, under the profile box with room between (owner: labels almost overlapped)
    cols = VGroup(VGroup(*cols[:3]).arrange(RIGHT, buff=0.15), VGroup(*cols[3:5]).arrange(RIGHT, buff=0.15),
                  VGroup(*cols[5:]).arrange(RIGHT, buff=0.15)).arrange(DOWN, buff=0.14)
    cols.scale(0.85)
    cols.next_to(prof, DOWN, buff=0.3).set_x(3.6)
    key = VGroup(body("a key would do:", size=13, color=GRAY_TEXT), chip("ss_customer_sk", OS, 12)).arrange(RIGHT, buff=0.2)
    key.next_to(cols, DOWN, buff=0.2).set_x(3.6)
    f.play(LaggedStart(*[FadeIn(c) for c in cols], lag_ratio=0.08), run_time=0.6)
    f.at(tk, "where a key would do")
    f.play(FadeIn(key, shift=UP * 0.05), run_time=0.35)
    f.at(tk, "and in date-range queries that read every row")
    blocks = VGroup(*[card(0.36, 0.36, VERT, radius=0.04) for _ in range(12)]).arrange(RIGHT, buff=0.06).move_to([3.6, -2.5, 0])
    blab = caps("projection sorted by store · every block read", size=9, color=GRAY_TEXT, spacing=0.18).next_to(blocks, DOWN, buff=0.12)
    f.play(FadeIn(blocks), FadeIn(blab), run_time=0.4)
    f.play(*[bl.box.animate.set_fill(VERT, 0.45) for bl in blocks], run_time=0.5)
