"""The live dashboard of a power run, replayed from results/<run>/timings.csv (facts.trace): one test clock, the
queries finished by each system as a line that grows with the clock, counters and the running query at the right,
callouts that appear after their event. Every step of a line is a recorded query end; nothing is interpolated.
Format of the earlier benchmark video at 7:07: the chart panel at the left with shaded bands, labelled in amber above
the chart, that grow while Firebolt runs its long queries; at the right four panels: the test clock, an amber gauge
(temporary files on the data disk, from the run's host samples: facts.temp_gb), queries finished, now running."""
from kit import *
import facts as F

CX0, CX1, CY0, CY1 = -5.75, 1.75, -2.5, 1.05       # the plot (room below for the time axis title and the legend)
RX0, RX1 = 2.75, 6.55                                # the panels at the right
NAMES = {"vertica": ("Vertica", VERT), "firebolt": ("Firebolt", FB)}
GAUGE_MAX = 400.0                                    # GB, full width of the gauge


def panel(x0, x1, y0, y1):
    return RoundedRectangle(corner_radius=0.12, width=x1 - x0, height=y1 - y0).set_fill(PANEL_FILL, 1) \
        .set_stroke(GRAY_DIM, 1, 0.5).move_to([(x0 + x1) / 2, (y0 + y1) / 2, 0])


def mmss(s: float) -> str:
    s = int(s)
    return f"{s // 60:02d}:{s % 60:02d}"


def stopped(track: str, q: str, at, again: bool = False):
    """The callout of a query Firebolt stopped itself (owner rule: who stopped it, why, after how long, Vertica's
    time; a pale or missing bar must never look as if we cut Firebolt short). at: its centre, as in callouts."""
    _, s, e, st = next(x for x in F.trace("firebolt", track) if x[0] == q)
    assert st != "ok", (track, q)
    return ("firebolt", q, [[(f"Query {int(q)}: ", CORAL), ("Firebolt stopped it itself" + (" again" if again else ""), WHITE_SOFT)],
                            [(f"after {e - s:.0f} s: not enough free disk", GRAY_TEXT)],
                            [(f"Vertica: {F.best('vertica', track)[q]:.1f} s", VERT)]], at)


class Dashboard:
    """track: "base" or "rewrite"; title: the line above the plot. callouts: [(system, query, [lines], (t, n))], each
    shown once that query of that system has ended (or stopped); (t, n): the centre of its box in data units (test
    second, queries finished), chosen in empty space so it covers no line. bands: Firebolt's long queries, shaded
    while they run and labelled above the chart."""

    def __init__(self, f, track: str, title: str, callouts=(), iteration: int = 1, bands=()):
        self.f = f
        self.tr = {p: F.trace(p, track, iteration) for p in NAMES}
        self.T = max(tr[-1][2] for tr in self.tr.values())
        self.clock = ValueTracker(0.0)
        self.temp = {p: F.temp_gb(p, track, iteration) for p in NAMES}
        self.bands = [next(x for x in self.tr["firebolt"] if x[0] == q) for q in bands]
        T = self.T * 1.02
        self.xs = lambda t: CX0 + (CX1 - CX0) * min(t, T) / T
        self.ys = lambda n: CY0 + (CY1 - CY0) * n / 99
        g = VGroup(panel(-6.6, 2.45, -3.55, 1.75))
        g.add(rich([("QUERIES FINISHED", GRAY_TEXT), ("  ·  higher is better", WHITE_SOFT), (f"  ·  {title}", GRAY_DIM)],
                   size=13, weight=BOLD).move_to([-6.35, 1.47, 0], aligned_edge=LEFT))
        for n in (0, 33, 66, 99):
            g.add(Line([CX0, self.ys(n), 0], [CX1, self.ys(n), 0]).set_stroke(GRAY_DIM, 1, 0.3),
                  body(str(n), size=12, color=GRAY_TEXT).move_to([CX0 - 0.12, self.ys(n), 0], aligned_edge=RIGHT))
        step = 300 if self.T > 900 else 120
        for t in range(0, int(T) + 1, step):
            g.add(body(mmss(t), size=11, color=GRAY_DIM).move_to([self.xs(t), CY0 - 0.2, 0]))
        # the time axis says what it is (owner 2026-12-03: "not clear what the bottom axis represents")
        g.add(body("time since the run started · mm:ss · each system ran alone · replay sped up", size=12, color=GRAY_TEXT)
              .move_to([(CX0 + CX1) / 2, CY0 - 0.45, 0]))
        lg = VGroup(*[VGroup(Line(ORIGIN, RIGHT * 0.45).set_stroke(c, 3), body(n, size=13, color=WHITE_SOFT)).arrange(RIGHT, buff=0.12)
                      for n, c in NAMES.values()])
        if bands:                                     # the shaded bands say what they are (owner: "empty space between the dashed lines")
            sw = Rectangle(width=0.45, height=0.22).set_fill(AMBER, 0.16).set_stroke(AMBER, 1, 0.6)
            lg.add(VGroup(sw, body("shaded: Firebolt busy with one long query", size=13, color=WHITE_SOFT)).arrange(RIGHT, buff=0.12))
        g.add(lg.arrange(RIGHT, buff=0.45).move_to([(CX0 + CX1) / 2, CY0 - 0.8, 0]))
        g.add(panel(RX0, RX1, 0.45, 1.75), caps("Test clock · mm:ss", size=11, color=GRAY_TEXT, spacing=0.12).move_to([RX0 + 0.25, 1.5, 0], aligned_edge=LEFT))
        g.add(panel(RX0, RX1, -0.95, 0.3), caps("Temp files on disk, GB", size=11, color=GRAY_TEXT, spacing=0.12).move_to([RX0 + 0.25, 0.05, 0], aligned_edge=LEFT))
        g.add(panel(RX0, RX1, -2.3, -1.1), caps("Queries finished", size=11, color=GRAY_TEXT, spacing=0.12).move_to([RX0 + 0.25, -1.35, 0], aligned_edge=LEFT))
        g.add(panel(RX0, RX1, -3.55, -2.45), caps("Now running", size=11, color=GRAY_TEXT, spacing=0.12).move_to([RX0 + 0.25, -2.7, 0], aligned_edge=LEFT))
        self.frame = g
        self.callouts = list(callouts)

    def _state(self, p):
        t = self.clock.get_value()
        done, running, pts = 0, None, [[self.xs(0), self.ys(0), 0]]
        for q, s, e, st in self.tr[p]:
            if e <= t:
                if st == "ok":
                    pts.append([self.xs(e), self.ys(done), 0])
                    done += 1
                    pts.append([self.xs(e), self.ys(done), 0])
            elif s <= t:
                running = (q, st)
        pts.append([self.xs(min(t, self.tr[p][-1][2])), self.ys(done), 0])
        return done, running, pts

    def _temp_at(self, p):
        t, v = self.clock.get_value(), 0.0
        for x, g in self.temp[p]:
            if x > t:
                break
            v = g
        return v

    def _band(self, q, s, e, st):
        def mk():
            t = self.clock.get_value()
            if t < s:
                return VGroup()
            x0, x1 = self.xs(s), self.xs(min(t, e))
            band = Rectangle(width=max(0.01, x1 - x0), height=CY1 - CY0).set_stroke(width=0).set_fill(AMBER, 0.08)
            band.move_to([(x0 + x1) / 2, (CY0 + CY1) / 2, 0])
            edges = VGroup(DashedLine([x0, CY0, 0], [x0, CY1 + 0.05, 0], dash_length=0.05).set_stroke(AMBER, 1, 0.5))
            if t >= e:
                edges.add(DashedLine([x1, CY0, 0], [x1, CY1 + 0.05, 0], dash_length=0.05).set_stroke(AMBER, 1, 0.5))
            lab = num(f"query {int(q)}", size=13, color=AMBER)
            if t >= e and st != "ok":                      # stopped: say so above the band, who stopped it if it fits
                lab = num(f"query {int(q)} · stopped by Firebolt", size=13, color=CORAL)
                if lab.width > x1 - x0 + 0.3:
                    lab = num(f"query {int(q)} · stopped", size=13, color=CORAL)
            lab.move_to([max((x0 + x1) / 2, x0 + lab.width / 2 + 0.05), CY1 + 0.2, 0])
            return VGroup(band, edges, lab)
        return always_redraw(mk)

    def _live(self):
        mobs = [self._band(q, s, e, st) for q, s, e, st in self.bands]
        for p, (name, col) in NAMES.items():
            def line(p=p, col=col):
                _, _, pts = self._state(p)
                if len(pts) < 2:
                    return VMobject()
                return VMobject().set_points_as_corners(pts).set_stroke(col, 2.6)
            mobs.append(always_redraw(line))
            mobs.append(always_redraw(lambda p=p, col=col: Dot(self._state(p)[2][-1], radius=0.055, color=col)))
        mobs.append(always_redraw(lambda: num(mmss(self.clock.get_value()), size=40, color=WHITE_SOFT)
                                  .move_to([RX0 + 0.25, 0.85, 0], aligned_edge=LEFT)))

        def gauge():
            g = VGroup()
            full = RX1 - RX0 - 2.15
            for j, (p, (name, col)) in enumerate(NAMES.items()):
                y = -0.32 - j * 0.36
                v = self._temp_at(p)
                frame = Rectangle(width=full, height=0.18).set_stroke(GRAY_DIM, 1, 0.7).move_to([RX0 + 1.2, y, 0], aligned_edge=LEFT)
                g.add(body(name, size=12, color=col).move_to([RX0 + 0.25, y, 0], aligned_edge=LEFT), frame)
                if v > 0.05:
                    g.add(Rectangle(width=max(0.02, full * min(v, GAUGE_MAX) / GAUGE_MAX), height=0.18).set_fill(AMBER, 0.75)
                          .set_stroke(AMBER, 1).move_to(frame, aligned_edge=LEFT))
                g.add(num("–" if not self.temp[p] else f"{v:,.0f}", size=17, color=AMBER).move_to([RX1 - 0.25, y, 0], aligned_edge=RIGHT))
            return g
        mobs.append(always_redraw(gauge))

        def counters():
            g = VGroup()
            for j, (p, (name, col)) in enumerate(NAMES.items()):
                d, _, _ = self._state(p)
                x = RX0 + 0.25 + j * 1.9
                g.add(body(name, size=12, color=col).move_to([x, -1.55, 0], aligned_edge=LEFT),
                      num(f"{d}", size=26, color=col).move_to([x, -1.9, 0], aligned_edge=LEFT))
            return g
        mobs.append(always_redraw(counters))

        def running():
            g = VGroup()
            for j, (p, (name, col)) in enumerate(NAMES.items()):
                _, r, _ = self._state(p)
                t = "done" if r is None and self.clock.get_value() >= self.tr[p][-1][2] else (f"query {int(r[0])}" if r else "")
                x = RX0 + 0.25 + j * 1.9
                g.add(body(name, size=12, color=col).move_to([x, -2.9, 0], aligned_edge=LEFT),
                      num(t, size=22, color=col).move_to([x, -3.22, 0], aligned_edge=LEFT))
            return g
        mobs.append(always_redraw(running))
        for p, q, lines, at in self.callouts:
            mobs.append(self._callout(p, q, lines, at))
        return VGroup(*mobs)

    def _callout(self, p, q, lines, at):
        _, s, e, st = next(x for x in self.tr[p] if x[0] == q)
        col = CORAL if st != "ok" else NAMES[p][1]
        txt = VGroup(*[rich(l, size=13, weight=NORMAL) for l in lines]).arrange(DOWN, buff=0.08, aligned_edge=LEFT)
        box = RoundedRectangle(corner_radius=0.08, width=txt.width + 0.36, height=txt.height + 0.28)
        box.set_fill(CARD_FILL, 0.96).set_stroke(col, 1.2, 0.9)
        done_before = sum(1 for x in self.tr[p] if x[2] <= s and x[3] == "ok")
        anchor = np.array([self.xs(e if st != "ok" else (s + e) / 2), self.ys(done_before), 0])   # a stop: where it stopped
        call = VGroup(box, txt.move_to(box)).move_to([self.xs(at[0]), self.ys(at[1]), 0])
        edge = call.get_top() if call.get_y() < anchor[1] else call.get_bottom()
        start = np.array([anchor[0], edge[1], 0]) if call.get_left()[0] < anchor[0] < call.get_right()[0] else edge
        ptr = VGroup(Line(start, anchor).set_stroke(col, 1.2, 0.9), Dot(anchor, radius=0.04, color=col))
        shown = VGroup(call, ptr)
        return always_redraw(lambda: shown.copy() if self.clock.get_value() >= e else VGroup())

    def show(self):
        self.f.play(FadeIn(self.frame), run_time=0.6)
        self.live = self._live()
        self.f.add(self.live)

    def run_to(self, t_data: float, until: float, min_time: float = 1.0):
        """Advance the clock to data second t_data, finishing at video second `until`."""
        rt = max(min_time, until - self.f.now())
        self.f.play(self.clock.animate.set_value(min(t_data, self.T)), run_time=rt, rate_func=linear)

    def start_of(self, p, q):
        return next(s for x, s, e, st in self.tr[p] if x == q)

    def end_of(self, p, q=None):
        return self.tr[p][-1][2] if q is None else next(e for x, s, e, st in self.tr[p] if x == q)

    def hide(self):
        self.f.play(FadeOut(VGroup(self.frame, self.live)), run_time=0.4)
        self.f.remove(self.live)
