"""Cold open, music only: Firebolt and Vertica face each other with a photo between them: sprinters in the blocks,
their bibs Q1..Q9 (the queries, before the start); then the landing page: the title on the left, the two systems and
the photo on the right."""
from pathlib import Path
from kit import *

TEXT_X = -6.6           # the title block's left edge
PHOTO = Path(__file__).resolve().parent.parent / "assets" / "pictures" / "Race_01.jpeg"


def photo(w: float) -> Group:
    im = ImageMobject(str(PHOTO))
    im.scale_to_fit_width(w)
    fr = Rectangle(width=im.width, height=im.height).set_stroke(GRAY_DIM, 1.2, 0.9).move_to(im)
    return Group(im, fr)


def build(f, t_end: float):
    fb = engine_card("Firebolt", FB, w=2.9, h=1.7, sub="Firebolt Core", size=32).move_to([-5.35, 0.15, 0])
    vt = engine_card("Vertica", VERT, w=2.9, h=1.7, sub="Vertica 26.3", size=32).move_to([5.35, 0.15, 0])
    pic = photo(6.6).move_to([0, 0.15, 0])
    cap = caps("TPC-DS · 99 queries · on your marks", size=12, color=GRAY_TEXT, spacing=0.25).next_to(pic, DOWN, buff=0.3)
    f.play(FadeIn(fb, shift=RIGHT * 0.3), FadeIn(vt, shift=LEFT * 0.3), run_time=0.9, rate_func=EASE_OUT)
    f.play(FadeIn(pic, scale=0.97), FadeIn(cap), run_time=1.0)
    # the moment before the start: a slow push in on the photo
    f.play(pic.animate.scale(1.03), run_time=max(2.0, min(4.4, t_end - f.now() - 6.0)), rate_func=linear)
    same = body("same machine · same data · same 99 queries", size=20, color=WHITE_SOFT).next_to(cap, DOWN, buff=0.25)
    f.play(FadeIn(same, shift=UP * 0.1), run_time=0.5)
    f.wait(0.6)

    # the landing page: the picture moves right, the title comes in on the left
    tgt = Group(fb.copy(), vt.copy(), Group(pic, cap).copy())
    tgt[0].move_to([-1.75, 0, 0]); tgt[1].move_to([1.75, 0, 0])
    tgt[2].next_to(Group(tgt[0], tgt[1]), DOWN, buff=0.45)
    tgt.scale(0.8).move_to([3.95, -0.1, 0])
    pc = Group(pic, cap)
    f.play(fb.animate.scale(0.8).move_to(tgt[0].get_center()), vt.animate.scale(0.8).move_to(tgt[1].get_center()),
           pc.animate.scale(0.8).move_to(tgt[2].get_center()), FadeOut(same), run_time=0.8, rate_func=EASE)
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
    f.play(FadeOut(block, shift=LEFT * 0.2), FadeOut(Group(fb, vt, pic, cap)), run_time=0.5)
