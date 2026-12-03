"""Pieces shared by the takes: the factor badge, the legend, tiles for the verdict."""
from kit import *


def fx(v: float) -> str:
    return f"{v:.1f}×" if v < 10 else f"{v:.0f}×"


def factor_badge(text: str, color: str = AMBER, size: float = 20) -> VGroup:
    t = num(text, size=size, color=color)
    box = RoundedRectangle(corner_radius=0.1, width=t.width + 0.32, height=t.height + 0.22)
    box.set_stroke(color, 1.4, 0.8).set_fill(color, 0.1)
    t.move_to(box)
    return VGroup(box, t)


def legend(items, size: float = 16) -> VGroup:
    g = VGroup()
    for name, col in items:
        sq = RoundedRectangle(corner_radius=0.04, width=0.24, height=0.24).set_fill(col, 1).set_stroke(width=0)
        g.add(VGroup(sq, body(name, size=size, color=GRAY_TEXT)).arrange(RIGHT, buff=0.12))
    return g.arrange(RIGHT, buff=0.5)


def tile(title: str, value: str, color: str, w: float = 3.7, h: float = 1.45, sub: str = "") -> VGroup:
    c = card(w, h, color)
    t = caps(title, size=12, color=color, spacing=0.18)
    v = num(value, size=30, color=WHITE_SOFT)
    items = [t, v] + ([body(sub, size=13, color=GRAY_TEXT)] if sub else [])
    inner = VGroup(*items).arrange(DOWN, buff=0.14).move_to(c)
    if inner.width > w - 0.3:
        inner.scale_to_fit_width(w - 0.3)
    g = VGroup(c, inner)
    g.card = c
    return g


def two_col(rows, size: float = 26, gap: float = 0.6, row_gap: float = 0.25) -> VGroup:
    """Name and value in two aligned columns: rows of (name, name colour, value, value colour)."""
    names = [bold(n, size=size, color=nc) for n, nc, _, _ in rows]
    vals = [num(v, size=size, color=vc) for _, _, v, vc in rows]
    wn, wv = max(m.width for m in names), max(m.width for m in vals)
    g = VGroup()
    for i, (n, v) in enumerate(zip(names, vals)):
        y = -i * (max(n.height, v.height) + row_gap)
        n.move_to([0, y, 0], aligned_edge=LEFT)
        v.move_to([wn + gap + wv, y, 0], aligned_edge=RIGHT)
        g.add(VGroup(n, v))
    return g


TRACK_NAMES = {"base": "Baseline", "design": "Tuned design", "rewrite": "Tuned design + rewritten queries"}


class Tracks(VGroup):
    """The power run per track, both systems side by side (charts/sf100_tracks_power_run.svg): one group per track, a
    bar per system (lower is better; a lower bound hatched), the value at the end of the bar."""

    def __init__(self, tracks=("base", "design", "rewrite"), x0: float = -2.4, width: float = 6.4, top: float = 1.3,
                 bar_h: float = 0.34, vmax: float = 2200.0, factors: bool = False):
        import facts as F
        super().__init__()
        self.groups = {}
        y = top
        for tr in tracks:
            g = VGroup()
            name = body(TRACK_NAMES[tr], size=17, color=WHITE_SOFT).move_to([x0 - 0.3, y - (bar_h + 0.08) / 2, 0], aligned_edge=RIGHT)
            g.add(name)
            for j, (p, col) in enumerate((("vertica", VERT), ("firebolt", FB))):
                v, lb = F.total(p, tr), F.lower_bound(p, tr)
                b = hbar(v, vmax, width, col, h=bar_h, text=F.fmt_s(v, lb), text_size=16)
                if lb:
                    b.bar.set_fill(col, 0.4).set_stroke(col, 1.2)
                b.move_to([x0, y - j * (bar_h + 0.08), 0], aligned_edge=LEFT)
                g.add(b)
            g.name, g.bars = name, VGroup(g[1], g[2])
            g.factor = None
            if factors:         # owner 2026-12-03: say plainly how much faster Vertica was in each track
                r = F.total("firebolt", tr) / F.total("vertica", tr)
                fb_ = factor_badge(("≥ " if F.lower_bound("firebolt", tr) else "") + f"{r:.1f}×", VERT, size=22)
                fb_.move_to([0, y - (bar_h + 0.08) / 2, 0])
                g.factor = fb_
            self.groups[tr] = g
            self.add(g)
            y -= 2 * (bar_h + 0.08) + 0.45
        if factors:          # one column, right of the longest bar text
            xr = max(g.bars.get_right()[0] for g in self.groups.values()) + 0.45
            for g in self.groups.values():
                g.factor.set_x(xr, direction=LEFT)
                g.add(g.factor)
            fx0 = self.groups[tracks[0]].factor
            self.factor_head = caps("Vertica faster by", size=10, color=VERT, spacing=0.18).next_to(fx0, UP, buff=0.18)
            self.add(self.factor_head)
        lg = legend([("Vertica", VERT), ("Firebolt", FB)])
        note = body("99 queries, best of 3 rounds · lower is better · ≥: includes queries Firebolt stopped itself, counted as 900 s", size=13, color=GRAY_DIM)
        self.foot = VGroup(lg, note).arrange(DOWN, buff=0.14).next_to(self, DOWN, buff=0.35)
        self.add(self.foot)

    def show(self, tr, run_time: float = 0.7):
        g = self.groups[tr]
        return AnimationGroup(FadeIn(g.name, shift=RIGHT * 0.1), *[grow(b, run_time) for b in g.bars], run_time=run_time)

    def show_factor(self, tr):
        g = self.groups[tr]
        anims = [FadeIn(g.factor, scale=0.8)]
        if tr == list(self.groups)[0] and hasattr(self, "factor_head"):
            anims.append(FadeIn(self.factor_head))
        return AnimationGroup(*anims)


def cross(size: float = 0.3, color: str = CORAL) -> VGroup:
    """An X: a query not finished."""
    return VGroup(Line([-0.5, -0.5, 0], [0.5, 0.5, 0]), Line([-0.5, 0.5, 0], [0.5, -0.5, 0])).set_stroke(color, 4).scale(size)


def before_after(label: str, color: str, before: str, after: str, x: float, y: float, w: float = 5.6) -> VGroup:
    """A row "label   before → after" for one system (the after value large, in colour)."""
    lab = body(label, size=15, color=GRAY_TEXT)
    b = num(before, size=20, color=GRAY_TEXT)
    ar = body("→", size=20, color=GRAY_TEXT)
    a = num(after, size=26, color=color)
    g = VGroup(lab, b, ar, a).arrange(RIGHT, buff=0.22).move_to([x, y, 0])
    g.after = a
    return g
