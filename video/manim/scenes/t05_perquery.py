"""Take 05 - query by query (baseline, SF100, best of 3): one bar per query, grown from query 1 to 99 (as the
compute-nodes demo at 2:17): up and blue where Vertica is faster, down and orange where Firebolt is faster, the height
the factor on a log scale; grey when the two are within 1.5 s ("about the same"); counters at the right. Then query 4,
the typical query (geometric mean), and the three queries that decide the total."""
from kit import *
from scenes.common import factor_badge
import facts as F

X0, X1, Y0 = -6.3, 3.3, -0.35        # the bars: x range, the 1x line
H = 1.45                              # height of 100x
MARGIN = 1.5
PX0, PX1, PY0, PY1 = -7.0, 3.65, -2.95, 1.9   # the chart panel
RX0, RX1 = 3.95, 6.85                         # the counter panels


def build(f, tk):
    v, b = F.best("vertica", "base"), F.best("firebolt", "base")
    unf = F.unfinished("firebolt", "base")
    qs = sorted(v)
    # owner 2026-12-03: make plain that these are the untuned runs, on both sides
    f.head(["Before any tuning: ", ("who is faster, query by query?", AMBER)],
           sub="SF100 · as delivered on both sides: default design, generated queries · best time per query")
    pitch = (X1 - X0) / len(qs)
    axis = Line([X0 - 0.1, Y0, 0], [X1 + 0.1, Y0, 0]).set_stroke(GRAY_TEXT, 1.2)
    grid = VGroup()
    for k, lab in ((1, "10×"), (2, "100×")):
        for sgn in (1, -1):
            y = Y0 + sgn * H * k / 2
            grid.add(DashedLine([X0, y, 0], [X1, y, 0], dash_length=0.06).set_stroke(GRAY_DIM, 0.8, 0.5),
                     body(lab, size=11, color=GRAY_DIM).move_to([X0 - 0.35, y, 0]))
    # the chart panel, as the dashboards (the earlier benchmark video at 7:07)
    frame = RoundedRectangle(corner_radius=0.12, width=PX1 - PX0, height=PY1 - PY0).set_fill(PANEL_FILL, 1) \
        .set_stroke(GRAY_DIM, 1, 0.5).move_to([(PX0 + PX1) / 2, (PY0 + PY1) / 2, 0])
    hdr = rich([("FACTOR PER QUERY", GRAY_TEXT), ("  ·  log scale", WHITE_SOFT), ("  ·  SF100, best of 3 rounds", GRAY_DIM)],
               size=13, weight=BOLD).move_to([PX0 + 0.25, PY1 - 0.25, 0], aligned_edge=LEFT)
    untuned = pill("no tuning · either side", AMBER, size=10).next_to(hdr, RIGHT, buff=0.4)
    f.play(FadeIn(frame), FadeIn(hdr), FadeIn(untuned), run_time=0.4)
    up = caps("Vertica faster", size=10, color=VERT, spacing=0.2).move_to([X1 - 0.9, Y0 + H + 0.3, 0])
    dn = caps("Firebolt faster", size=10, color=FB, spacing=0.2).move_to([X1 - 0.95, Y0 - H - 0.3, 0])
    xl = body("query 1 → 99 · grey: within 1.5 s of each other · hatched: Firebolt stopped it itself (factor at least)", size=12, color=GRAY_DIM
              ).move_to([(X0 + X1) / 2, Y0 - H - 0.75, 0])
    f.play(Create(axis), FadeIn(grid), FadeIn(up), FadeIn(dn), FadeIn(xl), run_time=0.6)

    bars, kinds = [], []
    for i, q in enumerate(qs):
        x = X0 + (i + 0.5) * pitch
        if abs(v[q] - b[q]) <= MARGIN:
            kind, col = "same", GRAY_DIM
        elif v[q] < b[q]:
            kind, col = "v", VERT
        else:
            kind, col = "f", FB
        ratio = max(v[q], b[q]) / max(min(v[q], b[q]), 1e-3)
        h = max(0.04, min(2.0, np.log10(max(ratio, 1.0))) / 2 * H)
        r = Rectangle(width=pitch * 0.72, height=h).set_stroke(width=0).set_fill(col, 0.9)
        r.move_to([x, Y0 + (h / 2 if kind == "v" else -h / 2), 0])
        if q in unf:
            r.set_fill(col, 0.35).set_stroke(CORAL, 1.0)
        r.q, r.kind = q, kind
        bars.append(r)
        kinds.append(kind)

    # counters at the right, one panel each
    rows = [("same", "Within 1.5 s", GRAY_TEXT), ("f", "Firebolt clearly faster", FB), ("v", "Vertica clearly faster", VERT)]
    shown = ValueTracker(0)
    PT = [(0.65, 1.9), (-0.7, 0.55), (-2.05, -0.8)]          # (bottom, top) of each panel
    panels = VGroup()
    for (lo, hi), (_k, lab, col) in zip(PT, rows):
        panels.add(RoundedRectangle(corner_radius=0.12, width=RX1 - RX0, height=hi - lo).set_fill(PANEL_FILL, 1)
                   .set_stroke(GRAY_DIM, 1, 0.5).move_to([(RX0 + RX1) / 2, (lo + hi) / 2, 0]),
                   caps(lab, size=11, color=GRAY_TEXT, spacing=0.12).move_to([RX0 + 0.25, hi - 0.25, 0], aligned_edge=LEFT))
    f.play(FadeIn(panels), run_time=0.3)

    def counts():
        n = int(shown.get_value())
        g = VGroup()
        for (lo, hi), (k, lab, col) in zip(PT, rows):
            c = sum(1 for kk in kinds[:n] if kk == k)
            g.add(num(str(c), size=34, color=col).move_to([RX0 + 0.25, lo + 0.42, 0], aligned_edge=LEFT))
        return g
    live = always_redraw(counts)
    f.add(live)
    f.at(tk, "On most of them")
    end = f.cue(tk, "Vertica on eleven", end=True)
    rt = max(4.0, end - f.now())
    f.play(LaggedStart(*[GrowFromEdge(r, DOWN if r.kind == "v" else UP) for r in bars], lag_ratio=1.0 / len(bars) * 2.2),
           shown.animate.set_value(len(bars)), run_time=rt, rate_func=linear)

    # query 4
    f.at(tk, "query four took")
    q4 = next(r for r in bars if r.q == "04")
    others = [r for r in bars if r is not q4]
    note = VGroup(rich([("Query 4: ", WHITE_SOFT), (f"Vertica {v['04']:.1f} s", VERT), ("  ·  ", GRAY_TEXT), (f"Firebolt {b['04']:.1f} s", FB)], size=16),
                  factor_badge(f"{v['04'] / b['04']:.0f}× faster on Firebolt", FB, size=14)).arrange(RIGHT, buff=0.25)
    note.move_to([q4.get_x(), Y0 - H - 0.9, 0], aligned_edge=LEFT).shift(LEFT * 0.1)
    ptr = Line([q4.get_x(), note.get_top()[1] + 0.05, 0], q4.get_bottom()).set_stroke(FB, 1.1, 0.8)
    f.play(*[r.animate.set_opacity(0.3) for r in others], FadeOut(xl), FadeIn(note), Create(ptr), run_time=0.6)

    f.at(tk, "Its typical query is faster too")
    gv, gf = F.geomean("vertica", "base"), F.geomean("firebolt", "base")
    gm = rich([("Typical query (geometric mean): ", WHITE_SOFT), (f"Vertica {gv:.2f} s", VERT), ("  ·  ", GRAY_TEXT),
               (f"Firebolt ≥ {gf:.2f} s", FB)], size=17).move_to([0, -3.55, 0])
    f.play(FadeIn(gm, shift=UP * 0.1), run_time=0.45)

    # the three queries that decide the total
    f.at(tk, "So why is its total so much higher", early=0.2)
    three = [r for r in bars if r.q in ("38", "85", "72")]
    f.play(FadeOut(note), FadeOut(ptr), FadeOut(gm), *[r.animate.set_opacity(0.15) for r in bars if r not in three],
           *[r.animate.set_fill(opacity=0.35 if r.q in unf else 0.9).set_stroke(opacity=1) for r in three], run_time=0.5)
    tags = VGroup(*[num(r.q, size=13, color=VERT).next_to(r, UP, buff=0.06) for r in three])
    tags.add(*[body("stopped by Firebolt", size=11, color=CORAL).next_to(r, RIGHT, buff=0.08).align_to(r, UP).shift(DOWN * 0.12)
               for r in three if r.q in unf])
    f.play(FadeIn(tags), run_time=0.3)
    f.at(tk, "cost Firebolt more than all the other ninety-six together")
    s3f = sum(b[q] for q in ("38", "85", "72"))
    s3v = sum(v[q] for q in ("38", "85", "72"))
    rest = sum(b[q] for q in qs if q not in ("38", "85", "72"))
    t = VGroup(rich([("Queries 38, 85, 72 on Firebolt: ", WHITE_SOFT), (f"≥ {s3f:,.0f} s", FB)], size=19),
               rich([("38 and 85: Firebolt stopped them itself, counted as 900 s", CORAL)], size=14),
               rich([("the other 96 together: ", GRAY_TEXT), (f"{rest:,.0f} s", FB)], size=17)).arrange(DOWN, buff=0.1)
    t.move_to([-1.5, -3.4, 0])
    f.play(FadeIn(t, shift=UP * 0.1), run_time=0.5)
    f.at(tk, "Vertica answers those three in fifteen seconds")
    tv = rich([("The same three on Vertica: ", WHITE_SOFT), (f"{s3v:.0f} s", VERT)], size=19).next_to(t, RIGHT, buff=0.6)
    if tv.get_right()[0] > 6.9:
        tv.shift(LEFT * (tv.get_right()[0] - 6.9))
    f.play(FadeIn(tv, shift=UP * 0.1), run_time=0.45)
