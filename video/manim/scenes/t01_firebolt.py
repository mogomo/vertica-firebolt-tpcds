"""Take 01 - Firebolt: storage and compute separate; tables sorted by a primary index (blocks skipped); a vectorized,
multi-threaded engine; aggregating indexes; caches off in this test; Firebolt Core, the same engine self-hosted."""
from kit import *

KW = VIOLET


def files_card(w=4.2, h=1.05) -> VGroup:
    c = card(w, h, GRAY_TEXT)
    cols = VGroup(*[icon_columns(FB, 0.36) for _ in range(5)]).arrange(RIGHT, buff=0.28)
    t = caps("compressed columnar files", size=10, color=GRAY_TEXT, spacing=0.2)
    VGroup(cols, t).arrange(DOWN, buff=0.12).move_to(c)
    g = VGroup(c, cols, t)
    g.card = c
    return g


def build(f, tk):
    f.head(["Firebolt: ", ("a cloud data warehouse built for speed.", FB)])
    st = files_card().move_to([0, -2.35, 0])
    st_lab = caps("storage", size=11, color=GRAY_TEXT, spacing=0.25).next_to(st, LEFT, buff=0.3)
    engines = VGroup(*[engine_card(n, FB, w=w, h=h, sub=s, size=20) for n, w, h, s in
                       (("Engine", 2.0, 1.05, "small"), ("Engine", 2.6, 1.3, "medium"), ("Engine", 3.2, 1.55, "large"))]
                     ).arrange(RIGHT, buff=0.55, aligned_edge=DOWN).move_to([0, 0.55, 0])
    eng_lab = caps("compute", size=11, color=GRAY_TEXT, spacing=0.25).next_to(engines, LEFT, buff=0.3)
    f.at(tk, "Storage and compute are separate")
    f.play(FadeIn(st, shift=UP * 0.15), FadeIn(st_lab), run_time=0.6)
    f.sub("storage and compute separate")
    f.at(tk, "engines of the size a workload needs")
    f.play(LaggedStart(*[FadeIn(e, shift=DOWN * 0.15) for e in engines], lag_ratio=0.2), FadeIn(eng_lab), run_time=0.8)
    # data really moves here: each engine reads the files it needs
    flows = VGroup(*[flow_line(st.card.box.get_top() + RIGHT * (k - 1) * 1.2, e.card.box.get_bottom(), FB, speed=0.7)
                     for k, e in enumerate(engines)])
    f.play(FadeIn(flows), run_time=0.4)

    # the primary index: blocks skipped
    f.at(tk, "Each table is sorted by a primary index", early=0.3)
    f.clear_stage(run_time=0.4)
    f.head(["Tables sorted ", ("by a primary index.", FB)], sub="a sparse index · the blocks a query does not need are skipped")
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    blocks = VGroup(*[card(0.95, 0.95, GRAY_TEXT, radius=0.06) for _ in months]).arrange(RIGHT, buff=0.1).move_to([0, 0.2, 0])
    labs = VGroup(*[body(m, size=15, color=GRAY_TEXT).move_to(b) for m, b in zip(months, blocks)])
    tab = caps("store_sales · sorted by sale date", size=11, color=GRAY_TEXT, spacing=0.22).next_to(blocks, UP, buff=0.25)
    f.play(LaggedStart(*[FadeIn(VGroup(b, l)) for b, l in zip(blocks, labs)], lag_ratio=0.05), FadeIn(tab), run_time=0.8)
    q = code_card([[("WHERE", KW), " sold_date ", ("BETWEEN", KW), " '2000-03-01' ", ("AND", KW), " '2000-05-31'"]],
                  label="QUERY", color=FB, size=16).move_to([0, -1.85, 0])
    f.at(tk, "lets a query skip every block")
    f.play(FadeIn(q, shift=UP * 0.1), run_time=0.4)
    hit = [2, 3, 4]
    f.play(*[blocks[i].animate.set_stroke(FB, 2.2, 1).set_fill(FB, 0.25) for i in hit],
           *[VGroup(blocks[i], labs[i]).animate.set_opacity(0.18) for i in range(12) if i not in hit], run_time=0.6)
    f.sub("3 of 12 blocks read · 9 skipped")

    # vectorized, multi-threaded
    f.at(tk, "The engine is vectorized", early=0.3)
    f.clear_stage(run_time=0.4)
    f.head(["A vectorized, ", ("multi-threaded engine.", FB)], sub="one query uses all 22 threads of the machine")
    lanes = VGroup(*[Line([-4.8, y, 0], [4.8, y, 0]).set_stroke(GRAY_DIM, 1, 0.6) for y in np.linspace(1.4, -2.8, 22)])
    lane_lab = caps("22 threads", size=11, color=GRAY_TEXT, spacing=0.25).next_to(lanes, LEFT, buff=0.3)
    f.play(Create(lanes, lag_ratio=0.02), FadeIn(lane_lab), run_time=0.6)
    batches = VGroup(*[RoundedRectangle(corner_radius=0.03, width=0.5, height=0.12).set_fill(FB, 0.85).set_stroke(width=0)
                       .move_to([-4.8 - (k % 3) * 0.9, ln.get_y(), 0]) for k, ln in enumerate(lanes)])
    f.add(batches)
    f.at(tk, "a single query uses every core")
    f.play(*[b.animate.shift(RIGHT * 9.4) for b in batches], run_time=1.6, rate_func=linear)
    f.remove(batches)

    # aggregating indexes
    f.at(tk, "And Firebolt offers aggregating indexes", early=0.3)
    f.clear_stage(run_time=0.4)
    f.head(["Aggregating indexes: ", ("totals kept ready.", FB)], sub="kept up to date on every insert · used by the optimizer by itself")
    code = code_card([[("CREATE AGGREGATING INDEX", KW), " ss_agg_cust_day"],
                      [("ON", KW), " store_sales (ss_customer_sk, ss_sold_date_sk,"],
                      ["    sum(ss_ext_list_price - ss_ext_discount_amt), ", ("count", KW), "(*));"]],
                     label="INDEX", color=FB, size=15).move_to([0, 0.95, 0])
    big = card(3.4, 1.9, GRAY_TEXT).move_to([-3.3, -1.75, 0])
    big_t = VGroup(bold("store_sales", size=18), body("288 million rows", size=14, color=GRAY_TEXT)).arrange(DOWN, buff=0.1).move_to(big)
    small = card(2.2, 0.95, FB).move_to([1.0, -1.75, 0])
    small_t = VGroup(bold("index", size=17, color=FB), body("one row per customer and day", size=12, color=GRAY_TEXT)).arrange(DOWN, buff=0.06).move_to(small)
    f.at(tk, "pre-aggregated copies of a table")
    f.play(FadeIn(code, shift=UP * 0.1), FadeIn(VGroup(big, big_t)), run_time=0.6)
    f.play(TransformFromCopy(big, small), FadeIn(small_t), run_time=0.7)
    f.at(tk, "that the optimizer uses by itself")
    qc = code_card([["SUM per customer and year"]], label="QUERY", color=GRAY_TEXT, size=14).move_to([5.0, -1.75, 0])
    f.play(FadeIn(qc, shift=LEFT * 0.1), run_time=0.4)
    arr = Arrow(qc.card.box.get_left(), small.box.get_right(), buff=0.1, stroke_width=2.4, max_tip_length_to_length_ratio=0.15).set_color(FB)
    f.play(GrowArrow(arr), run_time=0.5)
    f.at(tk, "In this test its caches were off")
    p = pill("result cache off · subresult cache cleared before every query", GRAY_TEXT, size=10).move_to([0, -3.3, 0])
    f.play(FadeIn(p, shift=UP * 0.1), run_time=0.4)

    # Firebolt Core
    f.at(tk, "The same engine is available as Firebolt Core", early=0.3)
    f.clear_stage(run_time=0.4)
    f.head(["Firebolt Core: ", ("the same engine, self-hosted.", FB)])
    a = node("container", FB, w=2.8, h=1.3, icon=icon_db(FB, 0.4), size=19).move_to([-2.0, 0.4, 0])
    b = node("single program", FB, w=2.8, h=1.3, icon=icon_bolt(FB, 0.4), size=19).move_to([2.0, 0.4, 0])
    f.at(tk, "a free, self-hosted edition")
    f.play(FadeIn(a, shift=UP * 0.1), FadeIn(b, shift=UP * 0.1), run_time=0.5)
    lic = pill("free · Elastic License 2.0", FB, size=11).move_to([0, -0.9, 0])
    f.play(FadeIn(lic, scale=0.9), run_time=0.4)
    f.at(tk, "That makes a fair test possible")
    fair = VGroup(*[chip(t, GRAY_TEXT, 17, "sans") for t in ("same machine", "same data", "same queries", "same procedure")]
                  ).arrange(RIGHT, buff=0.3).move_to([0, -2.2, 0])
    f.play(LaggedStart(*[FadeIn(c, shift=UP * 0.1) for c in fair], lag_ratio=0.25), run_time=1.2)
