"""Take 10 - reproduce: the public repository (address and QR code once it exists), the two commands that repeat every
run. The end card follows (film.py)."""
from kit import *

KW = VIOLET


def build(f, tk):
    f.head(["Every number, ", ("reproducible.", AMBER)], sub="scripts · results · charts · every query change, projection and index")
    addr = mono(REPO, size=30, color=WHITE_SOFT).move_to([0, 1.1, 0])
    items = [addr]
    qr = ROOT / "assets" / "qr_repo.json"
    if qr.exists():
        q = qr_code(1.7).move_to([4.9, -1.0, 0])         # beside the terminal card, clear of the address
        items.append(q)
    f.play(*[FadeIn(m, shift=UP * 0.1) for m in items], run_time=0.5)
    f.at(tk, "every query change")
    term = code_card([[("$", GRAY_TEXT), " SCALE=100 scripts/run_comparison.sh"],
                      [("$", GRAY_TEXT), " SCALE=100 scripts/run_tuned.sh"],
                      [("$", GRAY_TEXT), " ./tpcds.sh compare results/..."]], label="TERMINAL", color=GRAY_TEXT, size=17).move_to([0, -1.0, 0])
    f.play(FadeIn(term, shift=UP * 0.1), run_time=0.5)
    f.at(tk, "on your own hardware")
    f.play(Indicate(term.rows, color=AMBER, scale_factor=1.03), run_time=0.8)
