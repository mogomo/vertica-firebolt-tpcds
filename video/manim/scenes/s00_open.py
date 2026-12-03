"""Cold open, music only: Firebolt and Vertica face each other, the 99 TPC-DS queries between them light up column by
column; then the landing page: the title on the left, the two systems and the queries on the right."""
from kit import *

TEXT_X = -6.6           # the title block's left edge
COLS, ROWS = 11, 9      # 99 query tiles


def tiles(size: float = 0.26, gap: float = 0.08) -> VGroup:
    g = VGroup()
    for c in range(COLS):
        for r in range(ROWS):
            sq = RoundedRectangle(corner_radius=0.03, width=size, height=size).set_stroke(GRAY_DIM, 1.1, 0.8).set_fill(BG, 1)
            sq.move_to([(c - (COLS - 1) / 2) * (size + gap), ((ROWS - 1) / 2 - r) * (size + gap), 0])
            sq.col = c
            g.add(sq)
    return g


def build(f, t_end: float):
    fb = engine_card("Firebolt", FB, w=3.1, h=1.7, sub="Firebolt Core", size=34).move_to([-5.1, 0, 0])
    vt = engine_card("Vertica", VERT, w=3.1, h=1.7, sub="Vertica 26.3", size=34).move_to([5.1, 0, 0])
    grid = tiles().move_to([0, 0.1, 0])
    cap = caps("TPC-DS · 99 queries", size=12, color=GRAY_TEXT, spacing=0.25).next_to(grid, DOWN, buff=0.3)
    f.play(FadeIn(fb, shift=RIGHT * 0.3), FadeIn(vt, shift=LEFT * 0.3), run_time=0.9, rate_func=EASE_OUT)
    f.play(LaggedStart(*[FadeIn(s, scale=0.6) for s in grid], lag_ratio=0.004), FadeIn(cap), run_time=1.0)

    # the queries light up column by column: each tile takes both colours (both systems run every query)
    span = max(0.18, min(0.4, (t_end - f.now() - 6.0) / COLS))
    for c in range(COLS):
        col = [s for s in grid if s.col == c]
        f.play(*[s.animate.set_stroke(VERT if (s.col + i) % 2 else FB, 1.4, 0.95).set_fill(VERT if (s.col + i) % 2 else FB, 0.35)
                 for i, s in enumerate(col)], run_time=span)
    same = body("same machine · same data · same 99 queries", size=20, color=WHITE_SOFT).next_to(cap, DOWN, buff=0.25)
    f.play(FadeIn(same, shift=UP * 0.1), run_time=0.5)
    f.wait(0.6)

    # the landing page: the picture moves right, the title comes in on the left
    pic = VGroup(fb.copy(), vt.copy(), VGroup(grid, cap).copy())
    pic[0].move_to([-1.75, 0, 0]); pic[1].move_to([1.75, 0, 0])
    pic[2].next_to(VGroup(pic[0], pic[1]), DOWN, buff=0.45)
    pic.scale(0.8).move_to([3.95, -0.1, 0])
    f.play(Transform(fb, pic[0]), Transform(vt, pic[1]), Transform(VGroup(grid, cap), pic[2]), FadeOut(same),
           run_time=0.8, rate_func=EASE)
    t1 = rich([("Vertica", VERT), " vs ", ("Firebolt", FB)], size=64)
    t2 = bold("99 TPC-DS queries on one machine", size=30)
    sub = VGroup(*[body(s, size=20, color=GRAY_TEXT) for s in
                   ("Before and after tuning, measured", "scale factor 100 · 102 GB of flat files · one node each")]
                 ).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
    rule = Line(ORIGIN, RIGHT * max(t1.width, t2.width)).set_stroke(color=[VERT, FB], width=3)
    block = VGroup(t1, t2, rule, sub).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
    if block.width > 7.4:
        block.scale_to_fit_width(7.4)
    block.move_to([TEXT_X, 0.0, 0], aligned_edge=LEFT)
    f.play(FadeIn(t1, shift=RIGHT * 0.25), run_time=0.6, rate_func=EASE_OUT)
    f.play(FadeIn(t2, shift=RIGHT * 0.25), run_time=0.5)
    f.play(Create(rule), FadeIn(sub, shift=RIGHT * 0.15), run_time=0.6)
    f.hold_until(t_end - 0.5)
    f.play(FadeOut(block, shift=LEFT * 0.2), FadeOut(VGroup(fb, vt, grid, cap)), run_time=0.5)
