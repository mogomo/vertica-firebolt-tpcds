"""SVG bar charts for the product comparison (used by compare.py; standard library).

Every chart is a self-contained SVG with light and dark colors (prefers-color-scheme),
one series color per product (fixed order), thin bars with a rounded data end, values
on the caps, a legend, and a <title> per bar as tooltip. Rendered by GitHub in Markdown.
"""
from pathlib import Path

SERIES = [  # fixed order: slot 1 blue, 2 orange, 3 aqua, 4 yellow (validated in both modes)
    {"light": "#2a78d6", "dark": "#3987e5"},
    {"light": "#eb6834", "dark": "#d95926"},
    {"light": "#1baf7a", "dark": "#199e70"},
    {"light": "#eda100", "dark": "#c98500"},
]
STYLE = """<style>
  text { font-family: system-ui, -apple-system, "Segoe UI", sans-serif; font-size: 12px; fill: #52514e; }
  .ink { fill: #0b0b0b; } .muted { fill: #898781; } .title { font-size: 14px; font-weight: 600; fill: #0b0b0b; }
  .grid { stroke: #e1e0d9; stroke-width: 1; } .axis { stroke: #c3c2b7; stroke-width: 1; }
  .bg { fill: #fcfcfb; } .val { font-variant-numeric: tabular-nums; }
  .note { fill: #ffffff; stroke: #898781; stroke-width: 1; } .pointer { stroke: #898781; stroke-width: 1; }
  %s
  @media (prefers-color-scheme: dark) {
    text { fill: #c3c2b7; } .ink, .title { fill: #ffffff; } .muted { fill: #898781; }
    .grid { stroke: #2c2c2a; } .axis { stroke: #383835; } .bg { fill: #1a1a19; }
    .note { fill: #232322; stroke: #898781; }
    %s
  }
</style>"""


# a lower bound is drawn lighter with a dashed outline, so it reads as "at least this"
HATCH = ' fill-opacity="0.45" stroke="#898781" stroke-dasharray="3 2" stroke-width="1"'


def style(n):
    light = " ".join(f".s{i} {{ fill: {SERIES[i]['light']}; }}" for i in range(n))
    dark = " ".join(f".s{i} {{ fill: {SERIES[i]['dark']}; }}" for i in range(n))
    return STYLE % (light, dark)


def nice_max(v):
    """Axis top: a round number just above v."""
    if v <= 0:
        return 1
    mag = 10 ** len(str(int(v)))
    for f in (0.1, 0.12, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0):
        if v <= f * mag:
            return f * mag
    return mag


def fmt(v, unit):
    if unit == "s" and v >= 100:
        return f"{v:,.0f} s"
    if unit == "s" and v >= 10:
        return f"{v:.1f} s"
    return f"{v:,.2f} {unit}" if v < 10 else f"{v:,.1f} {unit}"


def header(title, read, items, left):
    """Title, the "how to read" line under it, and the legend row: items = [(css class, label, hatched)].
    Returns (svg parts, y of the legend row's bottom, legend width in px)."""
    out = [f'<text class="title" x="{left}" y="22">{title}</text>']
    y = 32
    if read:
        out.append(f'<text class="ink" x="{left}" y="41" font-size="12">{read}</text>')
        y = 50
    lx = left
    for cls, label, hatched in items:
        out.append(f'<rect class="{cls}" x="{lx}" y="{y}" width="10" height="10" rx="2"{HATCH if hatched else ""}/>'
                   f'<text x="{lx + 14}" y="{y + 9}">{label}</text>')
        lx += 14 + 7 * len(label) + 18
    return out, y + 10, lx - left


DNF = "pale bar: includes queries it did not finish (see the note above the bar)"
DNF_Q = "pale bar: a query that did not finish (see the note above it)"
NOTE_LH, NOTE_PAD, NOTE_GAP = 14, 7, 10      # note boxes: line height, padding, gap between boxes


def layout_notes(notes, xmin, xmax):
    """notes: [(x, lines)], x = the bar the note points at. Each note is a box in a strip above the plot, as
    near its bar as it can be, in rows so that no box overlaps another box and no pointer line crosses a box.
    Returns ([(x, x0, w, h, row, lines)], strip height)."""
    placed = []
    for x, lines in sorted(notes, key=lambda n: n[0]):
        w = 2 * NOTE_PAD + max(6.3 * len(t) for t in lines)
        h = 2 * NOTE_PAD + NOTE_LH * len(lines) - 3
        x0 = min(max(x - w / 2, xmin), xmax - w)
        row = 0
        while True:
            ok = True
            for (px, px0, pw, ph, prow, _) in placed:
                if prow == row and not (x0 + w + NOTE_GAP <= px0 or px0 + pw + NOTE_GAP <= x0):
                    ok = False      # two boxes in one row
                if prow > row and px0 - 4 <= x <= px0 + pw + 4:
                    ok = False      # this pointer would cross a box higher up
                if prow < row and x0 - 4 <= px <= x0 + w + 4:
                    ok = False      # this box would sit on a lower box's pointer
            if ok:
                break
            row += 1
        placed.append((x, x0, w, h, row, lines))
    rows = max((n[4] for n in placed), default=-1) + 1
    row_h = max((n[3] for n in placed), default=0) + NOTE_GAP
    return placed, rows * row_h, row_h


def draw_notes(placed, strip_top, strip_h, row_h, anchors):
    """The boxes (row 0 next to the plot) and a thin pointer from each box down to its bar (anchors[x] = y)."""
    out = []
    for x, x0, w, h, row, lines in placed:
        y0 = strip_top + strip_h - (row + 1) * row_h
        out.append(f'<rect class="note" x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}" rx="4"/>')
        for k, t in enumerate(lines):
            cls = "ink" if k == 0 else "muted"
            wt = ' font-weight="600"' if k == 0 else ""
            out.append(f'<text class="{cls}" x="{x0 + NOTE_PAD:.1f}" y="{y0 + NOTE_PAD + 9 + k * NOTE_LH:.1f}" font-size="11"{wt}>{t}</text>')
        out.append(f'<line class="pointer" x1="{x:.1f}" x2="{x:.1f}" y1="{y0 + h:.1f}" y2="{anchors[x]:.1f}"/>')
    return out


def bar_path(x, y, w, h, r=4):
    """Column with a rounded top (data end) and a square base on the baseline."""
    r = min(r, w / 2, h)
    return (f"M{x:.1f},{y + h:.1f} V{y + r:.1f} Q{x:.1f},{y:.1f} {x + r:.1f},{y:.1f} "
            f"H{x + w - r:.1f} Q{x + w:.1f},{y:.1f} {x + w:.1f},{y + r:.1f} V{y + h:.1f} Z")


def grouped_columns(title, unit, groups, series, values, path, note="", lower=None, read="", notes=None):
    """groups: x labels; series: legend names; values[s][g]: number or None;
    lower[s][g]: True when the value is a lower bound (labelled "≥", drawn hatched); notes[(s, g)]: lines of the
    note shown above that bar (why it is a lower bound)."""
    notes = notes or {}
    n_s, n_g = len(series), len(groups)
    band = max(120, n_s * 60 + 40)   # room for each column's value label
    if notes:
        band = max(band, 20 + max(6.3 * len(t) for ls in notes.values() for t in ls) + 2 * NOTE_PAD)
    bar = min(28, (band - 40) // n_s - 4)
    gap = (band - 40) // n_s - bar
    items = [(f"s{i}", s, False) for i, s in enumerate(series)]
    items += [(f"s{i}", f"{s}, {DNF}", True) for i, s in enumerate(series) if lower and any(lower[i])]
    head, legend_bottom, legend_w = header(title, read, items, 60)
    left = 60
    x_of = {}
    for g in range(n_g):
        x0 = left + g * band + (band - n_s * (bar + gap)) / 2
        for i in range(n_s):
            x_of[(i, g)] = x0 + i * (bar + gap) + bar / 2
    width0 = left + n_g * band + 20
    placed, strip_h, row_h = layout_notes([(x_of[k], ls) for k, ls in notes.items()], left - 50, width0 - 4)
    top, right, bottom = legend_bottom + 14 + strip_h + (8 if notes else 0), 20, 52
    plot_h = 220
    width = max(left + n_g * band + right, left + 8 * len(title) + right, left + 6 * len(note) + right,
                left + 7 * len(read) + right, left + legend_w + right)
    height = top + plot_h + bottom + (18 if note else 0)
    vmax = nice_max(max(v for row in values for v in row if v is not None) * 1.15)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
           f'viewBox="0 0 {width} {height}" role="img" aria-label="{title}">', style(n_s),
           f'<rect class="bg" width="{width}" height="{height}"/>'] + head
    for k in range(5):               # gridlines and ticks
        v = vmax * k / 4
        y = top + plot_h - plot_h * k / 4
        out.append(f'<line class="grid" x1="{left}" x2="{width - right}" y1="{y:.1f}" y2="{y:.1f}"/>'
                   f'<text class="muted val" x="{left - 8}" y="{y + 4:.1f}" text-anchor="end">{v:g}</text>')
    out.append(f'<line class="axis" x1="{left}" x2="{width - right}" y1="{top + plot_h}" y2="{top + plot_h}"/>')
    anchors = {}
    for g, name in enumerate(groups):
        x0 = left + g * band + (band - n_s * (bar + gap)) / 2
        out.append(f'<text class="ink" x="{left + g * band + band / 2}" y="{top + plot_h + 20}" text-anchor="middle">{name}</text>')
        for i, s in enumerate(series):
            v = values[i][g]
            if v is None:
                continue
            h = plot_h * v / vmax
            x = x0 + i * (bar + gap)
            y = top + plot_h - h
            lb = "≥ " if lower and lower[i][g] else ""
            tip = (" - " + " ".join(notes[(i, g)])) if (i, g) in notes else ""
            out.append(f'<path class="s{i}" d="{bar_path(x, y, bar, h)}"{HATCH if lb else ""}><title>{s}, {name}: {lb}{fmt(v, unit)}{tip}</title></path>'
                       f'<text class="ink val" x="{x + bar / 2:.1f}" y="{y - 6:.1f}" text-anchor="middle" font-size="11">{lb}{fmt(v, unit)}</text>')
            anchors[x + bar / 2] = y - 21
    out += draw_notes(placed, legend_bottom + 14, strip_h, row_h, anchors)
    if note:
        out.append(f'<text class="muted" x="{left}" y="{height - 8}" font-size="11">{note}</text>')
    out.append("</svg>")
    Path(path).write_text("\n".join(out))


def grouped_bars_h(title, unit, items, series, values, path, note="", lower=None, read=""):
    """Horizontal grouped bars: items = row labels, values[s][row]; lower[s][row]: True
    when the value is a lower bound (a query stopped at its time limit: "> x", hatched)."""
    n_s, n_r = len(series), len(items)
    bar, gap, row_h = 12, 2, n_s * 14 + 10
    leg = [(f"s{i}", s, False) for i, s in enumerate(series)]
    leg += [(f"s{i}", f"{s}: {DNF}", True) for i, s in enumerate(series) if lower and any(lower[i])]
    head, legend_bottom, legend_w = header(title, read, leg, 56)
    left, top, right, bottom = 56, legend_bottom + 14, 90, 16 + (18 if note else 0)
    plot_w = 520
    width = max(left + plot_w + right, left + legend_w + right, left + 7 * len(read) + right)
    height = top + n_r * row_h + bottom
    vmax = nice_max(max(v for row in values for v in row if v is not None) * 1.02)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
           f'viewBox="0 0 {width} {height}" role="img" aria-label="{title}">', style(n_s),
           f'<rect class="bg" width="{width}" height="{height}"/>'] + head
    for k in range(5):
        v = vmax * k / 4
        x = left + plot_w * k / 4
        out.append(f'<line class="grid" x1="{x:.1f}" x2="{x:.1f}" y1="{top}" y2="{top + n_r * row_h}"/>'
                   f'<text class="muted val" x="{x:.1f}" y="{top + n_r * row_h + 14}" text-anchor="middle">{v:g}</text>')
    out.append(f'<line class="axis" x1="{left}" x2="{left}" y1="{top}" y2="{top + n_r * row_h}"/>')
    for r, name in enumerate(items):
        y0 = top + r * row_h + 5
        out.append(f'<text class="ink" x="{left - 8}" y="{y0 + n_s * 7 + 4}" text-anchor="end">{name}</text>')
        for i, s in enumerate(series):
            v = values[i][r]
            if v is None:
                continue
            w = plot_w * v / vmax
            y = y0 + i * (bar + gap)
            rr = min(4, w / 2)
            d = (f"M{left},{y} H{left + w - rr:.1f} Q{left + w:.1f},{y} {left + w:.1f},{y + rr:.1f} "
                 f"V{y + bar - rr:.1f} Q{left + w:.1f},{y + bar} {left + w - rr:.1f},{y + bar} H{left} Z")
            lb = "> " if lower and lower[i][r] else ""
            out.append(f'<path class="s{i}" d="{d}"{HATCH if lb else ""}><title>{s}, query {name}: {lb}{fmt(v, unit)}'
                       f'{" (stopped at its time limit)" if lb else ""}</title></path>'
                       f'<text class="ink val" x="{left + w + 5:.1f}" y="{y + bar - 2}" font-size="11">{lb}{fmt(v, unit)}</text>')
    if note:
        out.append(f'<text class="muted" x="{left}" y="{height - 6}" font-size="11">{note}</text>')
    out.append("</svg>")
    Path(path).write_text("\n".join(out))


def ratio_bars(title, queries, ratios, names, path, note="", lower=None, cap=100.0, read="", notes=None):
    """One bar per query, diverging from 1x on a log scale: ratios[i] = time of names[1] / time of
    names[0] for queries[i]. Up (series 0 color): names[0] faster by that factor; down (series 1
    color): names[1] faster. lower[i]: the ratio is a lower bound (a query stopped at its limit:
    hatched). Ratios beyond cap are drawn at the cap and labelled with their value. notes[q]: lines of the note
    shown above the bar of query q (who stopped it and why)."""
    notes = notes or {}
    import math
    n = len(queries)
    bw, gap = 7, 2
    leg = [("s0", f"{names[0]} faster (bar up)", False), ("s1", f"{names[1]} faster (bar down)", False)]
    if lower:
        for k, cls in ((0, "s0"), (1, "s1")):
            if any(lb and r and (r >= 1) == (k == 0) for lb, r in zip(lower, ratios)):
                leg.append((cls, DNF_Q, True))
    head, legend_bottom, legend_w = header(title, read, leg, 56)
    left, right = 56, 24
    width0 = max(left + n * (bw + gap) + right, left + legend_w + right, left + 7 * len(read) + right)
    xq = {q: left + i * (bw + gap) + bw / 2 for i, q in enumerate(queries)}
    placed, strip_h, row_h = layout_notes([(xq[q], ls) for q, ls in notes.items()], 8, width0 - 8)
    top, bottom = legend_bottom + 22 + strip_h + (10 if notes else 0), 40 + (18 if note else 0)
    plot_h = 300
    width = max(left + n * (bw + gap) + right, left + legend_w + right, left + 7 * len(read) + right)
    height = top + plot_h + bottom
    lc = math.log10(cap)
    y_of = lambda r: top + plot_h / 2 - (plot_h / 2) * max(-lc, min(lc, math.log10(r))) / lc
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
           f'viewBox="0 0 {width} {height}" role="img" aria-label="{title}">', style(2),
           f'<rect class="bg" width="{width}" height="{height}"/>'] + head
    ticks = [t for t in (1 / 100, 1 / 10, 1 / 3, 1, 3, 10, 100) if 1 / cap <= t <= cap]
    for t in ticks:
        y = y_of(t)
        lab = "1x" if t == 1 else (f"{t:g}x" if t > 1 else f"{1 / t:g}x")
        out.append(f'<line class="{"axis" if t == 1 else "grid"}" x1="{left}" x2="{width - right}" y1="{y:.1f}" y2="{y:.1f}"/>'
                   f'<text class="muted val" x="{left - 6}" y="{y + 4:.1f}" text-anchor="end">{lab}</text>')
    y1 = y_of(1)
    anchors = {}
    for i, (q, r) in enumerate(zip(queries, ratios)):
        if r is None or r <= 0:
            continue
        x = left + i * (bw + gap)
        y = y_of(r)
        cls = "s0" if r >= 1 else "s1"
        top_y, h = (y, y1 - y) if r >= 1 else (y1, y - y1)
        lb = lower and lower[i]
        faster = names[0] if r >= 1 else names[1]
        factor = r if r >= 1 else 1 / r
        tip = (" - " + " ".join(notes[q])) if q in notes else ""
        out.append(f'<rect class="{cls}" x="{x:.1f}" y="{top_y:.1f}" width="{bw}" height="{max(h, 1):.1f}" rx="1.5"'
                   f'{HATCH if lb else ""}><title>query {q}: {faster} {"at least " if lb else ""}{factor:.1f}x faster{tip}</title></rect>')
        labelled = factor >= cap or (lb and factor >= 10)
        if labelled:
            ty = (top_y - 4) if r >= 1 else (top_y + h + 11)
            out.append(f'<text class="ink val" x="{x + bw / 2:.1f}" y="{ty:.1f}" font-size="9" text-anchor="middle">'
                       f'{"&gt;" if lb else ""}{factor:.0f}x</text>')
        anchors[x + bw / 2] = (top_y - 15 if labelled else top_y - 3) if r >= 1 else top_y - 3
        if q % 10 == 0 or i == 0:
            out.append(f'<text class="muted" x="{x + bw / 2:.1f}" y="{top + plot_h + 14}" font-size="10" text-anchor="middle">{q}</text>')
    out.append(f'<text class="muted" x="{left}" y="{top + plot_h + 30}" font-size="11">query number (1 to 99); '
               f'hover a bar for its factor</text>')
    out += draw_notes(placed, legend_bottom + 22, strip_h, row_h, anchors)
    if note:
        out.append(f'<text class="muted" x="{left}" y="{height - 6}" font-size="11">{note}</text>')
    out.append("</svg>")
    Path(path).write_text("\n".join(out))
