"""Take 08 - step 2, rewritten queries, same answers: query 4 rewritten (customer key instead of seven name columns);
the same 11 rewrites run on both, plus 4 of Firebolt's own; before/after per query for both systems side by side; the
fully tuned runs replayed (round 1, as recorded); the totals of all three tracks."""
from kit import *
from scenes.common import Tracks, before_after
from scenes.dash import Dashboard
import facts as F

KW = VIOLET


def fmt(prod, track, q):
    return "stopped by Firebolt" if q in F.unfinished(prod, track) and F.best(prod, track)[q] >= F.LIMIT else f"{F.best(prod, track)[q]:.1f} s"


def build(f, tk):
    f.head(["Step 2: queries rewritten ", ("to use the design.", AMBER)], sub="the same answers, checked")
    before = code_card([[("GROUP BY", KW), " c_customer_id, c_first_name, c_last_name,"],
                        ["  c_preferred_cust_flag, c_birth_country, c_login,"],
                        ["  c_email_address, d_year"]], label="QUERY 4 · GENERATED", color=GRAY_TEXT, size=15).move_to([0, 0.75, 0])
    after = code_card([[("GROUP BY", KW), " ss_customer_sk, d_year"],
                       [("-- the customer joined last, for the rows that qualify", GRAY_TEXT)]],
                      label="QUERY 4 · REWRITTEN", color=VERT, size=15).move_to([0, 0.75, 0])
    f.play(FadeIn(before, shift=UP * 0.1), run_time=0.5)
    f.at(tk, "totals per customer key instead of per name")
    f.play(ReplacementTransform(before, after), run_time=0.8)
    ideas = VGroup(*[chip(t, VERT, 15, "sans") for t in ("totals per customer key", "date filters on the keys", "one pass instead of a self-join")]
                   ).arrange(RIGHT, buff=0.3).move_to([0, -0.85, 0])
    f.play(FadeIn(ideas[0], shift=UP * 0.1), run_time=0.3)
    f.at(tk, "date filters on the keys")
    f.play(FadeIn(ideas[1], shift=UP * 0.1), run_time=0.3)
    f.at(tk, "one pass instead of a self-join")
    f.play(FadeIn(ideas[2], shift=UP * 0.1), run_time=0.3)
    f.at(tk, "Firebolt ran the same eleven")
    tags = VGroup(pill("11 rewrites · run on both", VERT, size=11),
                  pill("+ 4 of its own · queries 16, 38, 50, 85", FB, size=11)).arrange(RIGHT, buff=0.35).move_to([0, -2.0, 0])
    f.play(FadeIn(tags[0], shift=UP * 0.1), run_time=0.35)
    f.at(tk, "plus four rewrites of its own problem queries")
    f.play(FadeIn(tags[1], shift=UP * 0.1), run_time=0.35)

    # before -> after, both systems side by side (baseline -> tuned design + rewritten queries)
    f.at(tk, "On Vertica this changed everything", early=0.3)
    f.clear_stage(run_time=0.4)
    f.head(["Before → after, ", ("both systems.", AMBER)], sub="best time per query · baseline → tuned design + rewritten queries")
    hv = caps("Vertica", size=13, color=VERT, spacing=0.22).move_to([-3.4, 1.65, 0])
    hf = caps("Firebolt", size=13, color=FB, spacing=0.22).move_to([3.4, 1.65, 0])
    f.play(FadeIn(hv), FadeIn(hf), run_time=0.3)
    rows = []
    for i, (q, phrase) in enumerate((("04", "Query four went from sixty-seven seconds to two"), ("95", "query ninety-five from forty-one"),
                                     ("38", "On Firebolt, query thirty-eight now finished"), ("85", "But query eighty-five still took"))):
        y = 0.95 - i * 0.85
        lab = num(f"query {int(q)}", size=18, color=WHITE_SOFT).move_to([0, y, 0])
        rv = before_after("", VERT, fmt("vertica", "base", q), fmt("vertica", "rewrite", q), -3.4, y)
        rf = before_after("", FB, fmt("firebolt", "base", q), fmt("firebolt", "rewrite", q), 3.4, y)
        rows.append((phrase, VGroup(lab, rv, rf), q))
    tot = rich([("Vertica, 99 queries: ", WHITE_SOFT), (f"{F.total('vertica', 'design'):.1f} s → {F.total('vertica', 'rewrite'):.1f} s", VERT)], size=18
               ).move_to([-3.4, -2.75, 0])
    for phrase, g, q in rows:
        if q == "38":       # the spoken order: query 4, query 95, Vertica's total, then 38 and 85
            f.at(tk, "and the whole workload fell to three hundred and forty-seven seconds")
            f.play(FadeIn(tot, shift=UP * 0.1), run_time=0.4)
        f.at(tk, phrase)
        f.play(FadeIn(g, shift=UP * 0.1), run_time=0.45)
        if q == "85":
            c = rich([("Firebolt's join order only partly fixed", CORAL), (" · Vertica needs 2.9 s", GRAY_TEXT)], size=14
                     ).next_to(g, DOWN, buff=0.2)
            f.play(FadeIn(c), run_time=0.3)

    # both fully tuned, replayed
    f.at(tk, "Both systems now answered all ninety-nine queries", early=0.3)
    f.clear_stage(run_time=0.4)
    f.head(["Both fully tuned: ", ("all 99 queries.", AMBER)], sub="SF100 · round 1, replayed as recorded")
    tr85 = next(x for x in F.trace("firebolt", "rewrite") if x[0] == "85")
    d = Dashboard(f, "rewrite", "SF100, tuned design + rewritten queries, round 1", callouts=[
        ("firebolt", "85", [[("Query 85: ", CORAL), (f"{tr85[2] - tr85[1]:.0f} s in this round", WHITE_SOFT)]], (560, 30))],
        bands=("72", "85"))
    d.show()
    d.run_to(d.end_of("firebolt"), f.cue(tk, "almost twice as long", end=True), min_time=4.0)
    f.at(tk, "while Firebolt kept the faster typical query")
    d.hide()
    f.head(["Totals, ", ("best of 3 rounds.", AMBER)], sub="SF100 · 99 queries · lower is better")
    ch = Tracks(top=1.2, width=5.8, factors=True)
    f.play(ch.show("base"), ch.show("design"), ch.show("rewrite"), FadeIn(ch.foot), run_time=0.9)
    f.play(*[ch.show_factor(t) for t in ("base", "design", "rewrite")], run_time=0.45)
    gm = rich([("Typical query, fully tuned: ", WHITE_SOFT), (f"Vertica {F.geomean('vertica', 'rewrite'):.2f} s", VERT), ("  ·  ", GRAY_TEXT),
               (f"Firebolt {F.geomean('firebolt', 'rewrite'):.2f} s", FB)], size=17).move_to([0, -3.45, 0])
    f.play(FadeIn(gm, shift=UP * 0.1), run_time=0.4)
