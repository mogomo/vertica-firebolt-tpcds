# TPC-DS: Vertica vs Firebolt Core on the same machine

The TPC-DS decision-support workload (24 tables, 99 queries) run with **Vertica 26.3**
and **Firebolt Core** (single node, Docker image pinned by digest) on the same machine,
from the same flat files, with the same queries and the same procedure, at scale factors
10 and 100 (12 GB and 102 GB of raw data): first with each product's standard setup
(baseline), then, at SF100, tuned for the workload in two steps, the same for both
products: a physical design for the queries each product lost (Vertica projections and
live aggregate projections, Firebolt aggregating indexes), then queries rewritten by hand.
Everything needed to repeat every run is in this repository.

**Video (9 min):** [Vertica vs Firebolt, measured](https://youtu.be/fO2fa8RU3gg) on YouTube.

**In short (SF100, 99 queries, best of 3 iterations):**

| | Vertica | Firebolt |
|---|---:|---:|
| Baseline | **660.8 s**, 99 of 99 finished | ≥ 2,130.2 s, 97 of 99 finished |
| Tuned design (same queries) | **645.9 s**, 99 of 99 | ≥ 2,095.1 s, 97 of 99 |
| Tuned design + rewritten queries | **346.6 s**, 99 of 99 | 652.4 s, 99 of 99 |
| Geometric mean per query, fully tuned | 1.07 s | **0.65 s** |
| Faster by more than 1.5 s, fully tuned | 7 queries | **22 queries** (70 within 1.5 s of each other) |

Vertica finishes every query in every track and has the lower total in every track: less
than a third of Firebolt's with the standard setup, about half of it when both products
are fully tuned. Firebolt has the faster typical query: the lower geometric mean in every
track, and the clear win on more queries. Details: [Results](#results) below, the
side-by-side tables in [COMPARISON.md](COMPARISON.md), the article in [BLOG.md](BLOG.md),
every run in its own folder under `results/`.

## Rules of the comparison

The goal is a comparison a sceptical reader can accept, so both products get the same
conditions and their usual best-practice setup, and nothing else:

- **Same everything:** one machine (64 GB RAM, 22 CPU threads, NVMe SSD), the same OS
  settings, the same flat files, the same 99 queries (`dsqgen -QUALIFY Y`), a memory
  budget of about 40 GB and all 22 threads for each product. Only one database runs at a
  time (Docker itself is stopped while Vertica runs); the OS page cache is emptied before
  each product's load and run.
- **Each product set up the way its documentation recommends:**
  - Vertica: projections designed by the Database Designer for the 99 queries (on a
    sample, before the load), a resource pool for the query session (65% of RAM, planned
    concurrency 2), optimizer statistics.
  - Firebolt Core: `max_server_memory_usage: 40GiB` ([sql/firebolt/config.yaml](sql/firebolt/config.yaml)),
    a primary index (Firebolt's sort key) on every table: the date key and the item key
    on the fact tables, the surrogate key on the dimensions. Firebolt keeps its own
    storage statistics; there is no separate statistics step.
- **Not used by either** (baseline track): precomputed results (Vertica aggregate
  projections, Firebolt aggregating indexes), result caches, per-query hints or
  settings, hand-rewritten queries. Firebolt's result cache is off, and its subresult
  cache is cleared before every query (`CLEAR QUERY CACHE`), so no query reuses work of
  an earlier one. The queries get syntax-only changes, listed in [Query changes](#query-changes).
- **Same answers:** the results of the 99 queries were compared row by row between the
  two products at SF1, SF10 and SF100 (see [Answer check](#answer-check)).
- **Three tracks, never mixed:**
  - **Baseline** (the main result): the rules above, the generated queries.
  - **Tuned design** (SF100): the same generated queries; each product adds the structures it offers for
    precomputing work, designed from query profiles for the queries it lost: Vertica live aggregate
    projections and projections, Firebolt aggregating indexes. See [Tuned tracks](#tuned-tracks).
  - **Tuned design + rewritten queries** (SF100): the tuned design plus queries rewritten by hand, with the
    same answers and every change listed. Both products run the 11 rewrites written for the queries Vertica
    lost (Vertica's with projection hints where noted); Firebolt also runs 4 rewrites of the queries it lost
    (16, 38, 50, 85). Vertica answers these four in under 10 s each with the generated text.
- **Same time limit:** 900 s per query for both products. A query over its limit is
  stopped, reported as *did not finish* with its limit and not run again in the later
  iterations; every total that contains such a query is a lower bound (shown as `≥`).
  See [What the time limits mean](#what-the-time-limits-mean).

## Results

Dell Precision 3591 laptop (Intel Core Ultra 7 165H, 22 threads, 64 GB RAM, NVMe SSD),
Ubuntu 26.04, Vertica 26.3.0 (one node) and Firebolt Core 5.0 (one node), 2026-12-01 to 03.
All numbers, settings and the best time of every query: [COMPARISON.md](COMPARISON.md);
every run in its own folder under `results/`.

### Baseline

| | Vertica SF10 | Firebolt SF10 | Vertica SF100 | Firebolt SF100 |
|---|---:|---:|---:|---:|
| 99 queries, best of 3 iterations | **94.8 s** | ≥ 1,214.4 s | **660.8 s** | ≥ 2,130.2 s |
| Queries finished within 900 s | **99** | 98 | **99** | 97 |
| Geometric mean of the best time per query | 0.33 s | **≥ 0.26 s** | 1.34 s | **≥ 0.93 s** |
| Queries where it was faster by more than 1.5 s | 3 | **14** | 11 | **26** |
| Queries within 1.5 s of each other | 82 | | 62 | |
| Same 96 queries without 38, 85, 72 (SF100) | | | 642.4 s | **234.7 s** |
| Size in the database (flat files 12.0 / 102.5 GB) | 4.1 GB | **3.2 GB** | 39.2 GB | **30.6 GB** |
| Load: COPY / statistics | **33.8 s** / 3.7 s | 42.0 s / - | 443.6 s / 11.3 s | **310.0 s** / - |
| Largest memory of one query | **19.2 GiB** | 34.4 GiB | **38.2 GiB** | 105.6 GiB |

`≥`: lower bound, see below.

**The queries Firebolt did not finish.** Firebolt stopped them itself; no time limit cut them short:

| Query | Vertica | Firebolt ran for | Stopped by |
|---|---:|---:|---|
| 38 at SF100 | 7.8 s | 607 s | Firebolt itself: not enough free disk for its temporary data |
| 85 at SF100 | 2.9 s | 363 s | Firebolt itself: the same |
| 38 at SF10 | 1.1 s | 408 s | Firebolt itself: the same |

Firebolt stops a query when its temporary data would leave less than 25% of the disk free (its built-in default,
not changed here); query 38 had written 364 GB by then. The 900 s limit, the same for both products, stopped no
query. A stopped query was not run again in rounds 2 and 3 (each attempt writes hundreds of GB to the SSD) and counts
as 900 s, longer than it ran, so Firebolt's totals marked `≥` are lower bounds. With the rewritten queries, Firebolt
finished all 99. Details: [What the time limits mean](#what-the-time-limits-mean).

The two summary numbers point in opposite directions, and both are true. **Firebolt is
faster on most queries**, often by a wide margin on the large scans and aggregations
(query 4: 66.8 s on Vertica, 7.3 s on Firebolt; query 78: 65.8 s against 4.2 s), and its
geometric mean is lower. **Vertica finishes every query, and its total is less than a
third of Firebolt's**: three queries cost Firebolt more than all the others together -
query 38 (900 s, did not finish; Vertica 7.8 s), query 85 (900 s, did not finish; Vertica
2.9 s) and query 72 (91.8 s; Vertica 4.2 s). Where the time went, from the query profiles:
[Why each product wins where it wins](#why-each-product-wins-where-it-wins).

![Power run](charts/power_run.svg)

*Total time of the 99 queries (best of 3 rounds), SF10 and SF100: lower is better. A pale bar with a dashed outline: the total includes queries Firebolt stopped itself (not enough free disk for its temporary data), each counted as 900 s, so the real total is higher (≥); the note above the bar names them.*

![Geometric mean](charts/geomean.svg)

*The typical query (geometric mean of the 99 best times): lower is better. A pale, dashed bar is a lower bound, as above.*

![SF100 per query](charts/sf100_ratio_baseline.svg)

*SF100, baseline. One bar per query (1 to 99): up and blue where Vertica is faster, down and orange where Firebolt is faster; the taller the bar, the more times faster (log scale); a very short bar means about the same time. A pale bar with a dashed outline: a query Firebolt stopped itself (not enough free disk for its temporary data); the note above it says how long it ran and Vertica's time.*

![SF10 per query](charts/sf10_ratio_baseline.svg)

*The same at SF10.*

![Load](charts/load.svg)

*Time to load the flat files: lower is better.*

![Storage](charts/storage.svg)

*Space the data takes in the database: lower is better.*

### Tuned for the workload (SF100)

Each product was then tuned for the queries it lost, in two steps, and ran the 99 queries
again (3 iterations, same 900 s limit, page cache emptied):

1. **Tuned design, same queries:** the structures each product offers for precomputing
   work, designed from query profiles (Vertica `qprof`, Firebolt `EXPLAIN (ANALYZE)`):
   Vertica got live aggregate projections and re-sorted projections, Firebolt
   aggregating indexes. The query text is unchanged; each optimizer decides by itself
   when to use them.
2. **+ rewritten queries:** queries rewritten by hand, with the same answers. Both
   products run the 11 rewrites written for the queries Vertica lost; Firebolt also
   runs 4 rewrites of the queries it lost (16, 38, 50, 85).

What was built and changed, file by file: [Tuned tracks](#tuned-tracks).

| SF100 | Vertica baseline | Firebolt baseline | Vertica tuned design | Firebolt tuned design | Vertica tuned design + rewritten queries | Firebolt tuned design + rewritten queries |
|---|---:|---:|---:|---:|---:|---:|
| 99 queries, best of 3 iterations | **660.8 s** | ≥ 2,130.2 s | **645.9 s** | ≥ 2,095.1 s | **346.6 s** | 652.4 s |
| Queries finished within 900 s | **99** | 97 | **99** | 97 | 99 | 99 |
| Geometric mean of the best time per query | 1.34 s | **≥ 0.93 s** | 1.32 s | **≥ 0.80 s** | 1.07 s | **0.65 s** |
| Faster than the other product by more than 1.5 s | 11 | **26** | 8 | **26** | 7 | **22** |
| Same 96 queries without 38, 85, 72 | 642.4 s | **234.7 s** | 628.1 s | **197.4 s** | 329.1 s | **143.7 s** |
| Queries rewritten | 0 | 0 | 0 | 0 | 11 | 15 |
| Time to build the tuned design | - | - | 339.0 s | **133.2 s** | 339.0 s | **133.2 s** |
| Size in the database, with the tuned design | 39.2 GB | **30.6 GB** | 77.9 GB | **34.2 GB** | 77.9 GB | **34.2 GB** |
| Largest memory of one query | **38.2 GiB** | 105.6 GiB | **38.2 GiB** | 718.1 GiB (query 38, as Firebolt records it; spilled) | **22.6 GiB** | 105.6 GiB |

All answers of the tuned runs are the answers of the baseline runs (Vertica tuned vs
Vertica baseline: 96 identical, 2 in another order, query 65 another of several tied rows
at its `LIMIT`; Firebolt tuned vs Firebolt baseline: identical or the same rows in another
order). Queries 38 and 85, which Firebolt answers only with the rewrites, give exactly
Vertica's answers.

- **Same queries, tuned design:** each optimizer used the new structures only where a
  query matches them. Vertica's live aggregate projections served queries 4 and 11 in
  part (15 s gained in the best iteration); its design doubles the storage, because two
  projections are full date-sorted copies of the two largest tables. Firebolt's
  aggregating indexes served queries 4, 11, 23, 28, 38, 74, 87, 88 and 99 (35 s gained);
  queries 38 and 85 still did not finish.
- **Rewritten queries:** Vertica's 11 rewrites (totals per customer *key* instead of
  per customer name, filters on the date keys, aggregation before the join, one pass
  instead of a self-join) took its total from 645.9 s to 346.6 s. The same 11 rewrites
  helped Firebolt less (most of those queries were already fast on Firebolt); its own 4
  rewrites made queries 38 and 85 finish: query 38 in 0.6 s, query 85 in 406 s (Vertica:
  2.9 s), where Firebolt's join order is only partly fixed by the rewrite. Firebolt's
  remaining slow queries are 85 and 72 (100 s; Vertica 4.3 s).

![SF100 tracks, power run](charts/sf100_tracks_power_run.svg)

*Total time of the 99 queries in each step: baseline, tuned design, tuned design + rewritten queries. Lower is better. A pale bar with a dashed outline: the total includes queries Firebolt stopped itself (not enough free disk for its temporary data), each counted as 900 s, so the real total is higher (≥); the note above the bar names them.*

![SF100 tracks, geometric mean](charts/sf100_tracks_geomean.svg)

*The typical query in each step: lower is better. A pale, dashed bar is a lower bound.*

![SF100 tuned design per query](charts/sf100_ratio_tuned_design.svg)

*SF100, tuned design (same queries). One bar per query (1 to 99): up and blue where Vertica is faster, down and orange where Firebolt is faster; the taller the bar, the more times faster (log scale); a very short bar means about the same time. A pale bar with a dashed outline: a query Firebolt stopped itself (not enough free disk for its temporary data); the note above it says how long it ran and Vertica's time.*

![SF100 rewritten queries per query](charts/sf100_ratio_tuned_queries.svg)

*SF100, both fully tuned (every query finished on both). One bar per query (1 to 99): up and blue where Vertica is faster, down and orange where Firebolt is faster; the taller the bar, the more times faster (log scale); a very short bar means about the same time.*

**Before and after, per tuning step** (best time per query; baseline → tuned design →
tuned design + rewritten queries):

| Query | Vertica: what helped | Vertica | Firebolt: what helped | Firebolt |
|---:|---|---|---|---|
| 4 | live aggregate projection + rewrite | 66.8 → 61.4 → **2.0 s** | aggregating index + rewrite | 7.3 → 2.3 → **0.6 s** |
| 5 | rewrite + date-sorted projections (hint) | 34.1 → 34.3 → **5.2 s** | rewrite | 3.5 → 3.5 → **2.8 s** |
| 11 | live aggregate projection + rewrite | 32.3 → 28.2 → **1.1 s** | aggregating index + rewrite | 4.4 → 1.5 → **0.5 s** |
| 14 | live aggregate projections + rewrite + date-sorted projections (hint) | 58.1 → 57.5 → **9.6 s** | rewrite | 13.5 → 12.3 → **12.2 s** |
| 16 | - (not rewritten) | 9.3 → 9.2 → 9.4 s | rewrite | 13.2 → 13.3 → **3.3 s** |
| 22 | rewrite | 16.1 → 16.1 → **1.3 s** | rewrite | 6.9 → 6.8 → **0.4 s** |
| 23 | live aggregate projection + rewrite | 54.8 → 52.2 → **28.0 s** | aggregating index + rewrite | 36.8 → 27.7 → **12.8 s** |
| 28 | - | 1.0 s | aggregating index | 5.4 → **0.4** → 0.5 s |
| 38 | - (not rewritten) | 7.8 → 7.6 → 7.7 s | aggregating index (not enough) + rewrite | > 900 → > 900 → **0.6 s** |
| 39 | rewrite | 16.0 → 16.1 → **2.6 s** | rewrite | 0.8 → 0.8 → 0.7 s |
| 50 | - (not rewritten) | 2.2 s | rewrite | 7.7 → 8.2 → **1.1 s** |
| 72 | - | 4.2 → 4.3 → 4.3 s | - | 91.8 → 95.1 → 99.7 s |
| 74 | live aggregate projection + rewrite | 10.7 → 10.1 → **1.0 s** | aggregating index + rewrite | 2.4 → 1.8 → **0.5 s** |
| 75 | rewrite | 27.1 → 26.8 → **19.3 s** | rewrite | 2.6 → 2.6 → 2.7 s |
| 78 | rewrite + item/customer-sorted projections (hint) | 65.8 → 65.6 → **38.5 s** | rewrite | 4.2 → 4.2 → 4.2 s |
| 85 | - (not rewritten) | 2.9 s | rewrite | > 900 → > 900 → **406.0 s** |
| 87 | - | 7.5 s | aggregating index | 3.8 → **0.9** → 0.9 s |
| 88 | - | 0.8 s | aggregating index | 8.6 → **0.2** → 0.3 s |
| 95 | rewrite | 41.0 → 40.9 → **1.6 s** | rewrite | 11.7 → 11.8 → **1.0 s** |
| 99 | - | 0.9 s | aggregating index | 2.4 → **0.2** → 0.2 s |

The time of every query in every run: [COMPARISON.md](COMPARISON.md).

### Why each product wins where it wins

- **Vertica's losses (baseline):** the profiles of the queries it lost show large hash
  aggregations over tens of millions of groups that spill to disk (288 spill events per
  iteration at SF100), grouping by wide text columns where a key would do, and
  date-range queries that read every row of `store_sales`, because the designed
  projection that covers most of its columns is sorted by store first. The rewrites
  remove exactly these: group by keys, restrict by date keys, aggregate before the join.
  Queries 75 and 78 remain slower than on Firebolt: both left-join each sales table with
  its returns table over several years of sales before aggregating, and Firebolt's engine
  runs these large joins much faster.
- **Firebolt's losses (baseline):** planning and very large distinct sets. Query 85 is
  planned as a join of a 1.9-million-row table with itself before the filtering join
  (about 27 billion rows); query 72 spends most of its time in one join of catalog_sales
  with inventory (174 million rows on the build side); query 38 (customers who bought in
  all three channels) spills its distinct sets until the disk guard stops it (queries 38
  and 85 together write about 300 GB of temporary files per iteration). Query 16 joins
  catalog_sales with itself on the order number, query 50 joins all store_sales rows
  before the filter on the returns. The rewrites remove these (one pass with a count of
  channels in query 38, one row per order in query 16, the month's returns first in
  query 50, each return joined with its own demographics rows first in query 85); query
  85 still takes 406 s, and query 72 was not rewritten.
- **Short queries:** on queries of well under a second, a fixed cost outside the engine
  decides: about 0.025 s per query for Vertica's client against 0.065 s for Firebolt's
  HTTP interface, measured on the smallest queries.

## Tuned tracks

The baseline profiles (qprof of the 16 queries Vertica lost the most time on) showed where Vertica spent its time: hash GROUP BYs over tens of millions of groups after joins (spilled to disk even with twice the memory),
grouping by wide text columns (customer names) instead of keys, date-range queries reading every row because the
designed projection that covers the most columns of `store_sales` leads with the store key, and the optimizer not
pushing aggregations below joins ("aggregate columns not materialized").

What did not help (measured on the 16 queries Vertica lost most, SF100): a resource pool planned for one query at a
time (each query 36 instead of 19 GB: 540 s vs 510 s); partially sorted GROUP BY; 10 projections re-sorted on
customer / item keys (537 s); dropping the two misleading designed projections so the date-sorted copies take over
(sum of all 99 queries 660 s vs 657 s: some queries gained, others lost more).

**Tuned design, Vertica** (`sql/vertica/tuned/*.sql`, applied after the load by `./tpcds.sh tune`):

| File | What | For |
|---|---|---|
| `lap_customer_year.sql` | live aggregate projections per customer and sales day, summing exactly the expression each query sums | queries 4, 11, 74 |
| `lap_customer_q23.sql` | live aggregate projection per customer and day: `sum(ss_quantity*ss_sales_price)` | query 23 |
| `lap_sales_day_q14.sql` | sum and count of `quantity*list_price` per sales day, per channel | query 14 |
| `projections_date_item.sql` | full date-sorted copies of store_sales / catalog_sales; narrow (item, customer)-sorted copies of the three sales tables | date-range queries; query 78 |

With the generated SQL, the Vertica optimizer used the live aggregate projections for queries 4 and 11 only.

**Tuned design, Firebolt** (`sql/firebolt/tuned/agg_indexes.sql`, applied after the load by `./tpcds.sh tune`;
from `EXPLAIN (ANALYZE)` profiles of the queries Firebolt lost by more than 1.5 s; each index measured alone, same
answers). Built in 133.2 s at SF100, 3.6 GB:

| Index | What | For | Effect (SF100, best time) |
|---|---|---|---|
| `ss_agg_cust_day`, `cs_agg_cust_day`, `ws_agg_cust_day` | one per sales table, per customer and sales day, with the aggregates of queries 4, 11, 74 and 23 in the exact form of the Firebolt query text; the automatic `COUNT(*)` also gives the distinct customer-days of query 38 | queries 4, 11, 23, 74 (used also by 38, 87) | q4 7.3 → 2.3 s, q11 4.4 → 1.5 s, q87 3.8 → 0.9 s |
| `ss_agg_time_hd_store` | store_sales rows counted per sales time, household and store | query 88 | 8.6 → 0.2 s |
| `ss_agg_qty_price` | store_sales per quantity, list price, coupon and wholesale cost: count and average of the list price | query 28 | 5.4 → 0.4 s |
| `cs_agg_ship_delay` | catalog_sales per ship date, warehouse, ship mode and call center: the five shipping-delay buckets | query 99 | 2.4 → 0.2 s |

Tried and not kept: an index per quantity for query 9 and one per store and day for query 59 (not used by the
optimizer: it merges the 15 subqueries of query 9 before matching indexes, and query 59 sums a `CASE` on a
`date_dim` column), and one per item, store and day for query 47 (used, but 5.1 → 11.2 s and 2.6 GB). No aggregating
index fits queries 16, 38, 50, 72, 85 (joins of two large tables, join order). A table has one primary index (sort
key), already date + item on the fact tables; no profile pointed at a scan it could prune further.

**Rewritten queries** (used with `TUNED=yes`; each file says what changed and why; the answers were checked against
the baseline answers). The 11 rewrites written for the queries Vertica lost run on both products:
`sql/vertica/tuned/queries/queryNN.sql` and, in Firebolt syntax (projection hints removed, the syntax changes of
[Query changes](#query-changes) applied), `sql/firebolt/tuned/queries/queryNN.sql`:

| Query | Change |
|---|---|
| 4, 11, 74 | totals per customer *key* and year (served by the live aggregate projections), the years side by side, `customer` joined only for the qualifying rows; instead of grouping by seven customer text columns and joining the yearly totals on `customer_id` |
| 5 | each `UNION ALL` branch restricted to the date keys of the 15-day window (and the web returns before their join to web_sales); store / catalog sales read from the date-sorted projections (hint `PROJS`) |
| 14 | `cross_items`: distinct item keys per channel first, then their (brand, class, category); `avg_sales` as sum / count from the live aggregate projections; date-sorted projections (hint `PROJS`) |
| 22 | inventory summed and counted per item first, then joined to `item` and rolled up (average = sum / count) |
| 23 | frequent items grouped by (item key, date key); customer totals by customer key, served by the live aggregate projection |
| 39 | statistics only for the two months the result uses; grouped by warehouse key (the name is not in the result) |
| 75 | each sales branch restricted to the two years the result uses |
| 78 | the year the result keeps, grouped by (item, customer) on the (item, customer)-sorted projections (hint `PROJS`): pipelined GROUP BY and merge joins |
| 95 | "orders shipped from two warehouses" as `min(warehouse) <> max(warehouse)` per order instead of joining web_sales with itself |

Firebolt also runs 4 rewrites of the queries it lost (`sql/firebolt/tuned/queries/`; query 16 per scale factor in
`sf<N>/query16.sql`, because its generated text depends on the scale factor). Vertica answers these four in under
10 s each with the generated text, so it runs them unchanged:

| Query | Change |
|---|---|
| 16 | "another row of the same order shipped from another warehouse" as `min(warehouse) <> max(warehouse)` per order (as query 95) instead of a correlated `EXISTS` over catalog_sales |
| 38 | the distinct (last name, first name, date) of each channel, tagged with the channel, put together with `UNION ALL` and grouped: a group of 3 rows was found in all three channels; instead of two `INTERSECT`s |
| 50 | the returns of the month first; store_sales reduced to their tickets before the join with store and the sales date |
| 85 | each web return joined with its two demographics rows first, keeping the wanted status combinations; then sales, page, address, date and reason |

## What the time limits mean

- Every query has the same limit, 900 s, in both products and at both scale factors.
- **Firebolt's disk guard.** When a query needs more memory than it has, Firebolt writes
  intermediate data to disk (spilling). It refuses to spill further when the disk would
  have less than 25% free space left (`spill_space_ratio_threshold`) and stops the query
  with *"Cannot proceed with spilling: not enough free disk space"*. Such a query is
  treated exactly like a time-out: reported as *did not finish*, counted with 900 s, not
  run again in iterations 2 and 3 (each attempt writes hundreds of GB to the SSD:
  query 38 spilled 435.6 GiB before it stopped in a first SF10 run). Its status in
  `timings.csv` is `spill_limit`; the seconds column keeps the time at which it stopped.
- An engine error that is not one of these two would be recorded as `error` in that
  iteration, with no retry.
- **Correction note:** the Vertica SF10 run was made with a 3600 s limit by mistake
  (the chain did not pass the 900 s setting on). No Vertica query came near 900 s
  (the whole SF10 power run takes about 94 s), so no number changes;
  `CORRECTION.md` in that results folder says so.

## Query changes

The queries are generated by the TPC `dsqgen` tool with the qualification parameters,
so both products run the same SQL. Each product then gets only the changes it needs to
accept the queries and compute the same answers.

Vertica (`scripts/vertica/rewrite.py`):

| Change | Queries | Reason |
|---|---|---|
| `date + 30 days` -> `date + 30` | 5, 12, 16, 20, 21, 32, 37, 40, 77, 80, 82, 92, 94, 95, 98 | Vertica adds days with `date + integer` |
| alias added to derived tables (`from (select ...) dt1`) | 2, 14, 23, 49 | Vertica requires an alias for a subquery in `FROM` |
| `(select count(*) ... correlated) > 0` -> `exists (select * ...)` | 41 | correlated subquery with `COUNT` is not supported; `EXISTS` is equivalent |

Firebolt (`scripts/firebolt/rewrite.py`; in all, 62 of the 99 queries change):

| # | Change | Queries | Reason |
|---|---|---|---|
| 1 | `date + 30 days` -> `date + 30` | 5, 12, 16, 20, 21, 32, 37, 40, 77, 80, 82, 92, 94, 95, 98 | `date + integer` adds days and stays a date (`+ interval` would give a timestamp) |
| 2 | an output alias inside an `ORDER BY` expression -> the expression it names | 36, 70, 86 | Firebolt resolves an alias in `ORDER BY` only as a whole sort key |
| 3 | `integer / integer` -> `cast(a as numeric) / b` | 21, 34, 73, 78, 83 | Firebolt truncates integer division; Vertica divides integers as decimals (e.g. `hd_dep_count / hd_vehicle_count > 1.2`) |
| 4 | `(select count(*) ... correlated) > 0` -> `exists (select * ...)` | 41 | the same text Vertica runs |
| 5 | `stddev_samp(<integer column>)` -> `stddev_samp(cast(... as double precision))` | 17, 39 | Firebolt computes standard deviations of floating-point input only; Vertica converts the integer itself |
| 6 | `cast(... as decimal(7,2))` -> `cast(... as decimal(18,2))` | 5 | every money column is `decimal(18,2)` in the Firebolt schema (see below), and Firebolt does not unite decimals of different precision; same scale, same values |
| 7 | `a / b` -> `cast(a as double precision) / b` | 2, 4, 11, 12, 17, 20, 21, 23, 31, 36, 39, 47, 49, 53, 54, 57, 58, 59, 61, 63, 66, 74, 75, 83, 89, 90, 98 | Firebolt keeps the scale of a decimal operand in a division (`decimal(18,2) / decimal(18,2)` gives 0.33 for 1/3), so ratios lose their digits and comparisons such as `ratio > ...` select other rows; Vertica keeps the digits. Integer ratios already exact by change 3 stay exact (query 78 rounds them to 2 digits, as Vertica does) |
| 8 | `avg(x)` -> `avg(cast(x as double precision))` | 1, 6, 7, 9, 13, 14, 17, 18, 22, 24, 26, 27, 28, 30, 32, 35, 39, 44, 47, 53, 57, 63, 65, 81, 85, 89, 92 | Firebolt returns the average of a `decimal(18,2)` column as `decimal(18,2)`, so rankings by an average get ties Vertica does not have (query 44) |
| 9 | `coalesce(x, 0.0)` -> `coalesce(x, 0)` | 75 | a literal with a decimal point is a `DOUBLE` in Firebolt (an exact number in Vertica): the money value became 595.6199999999999 instead of 595.62, and `UNION` kept rows Vertica removes as duplicates |

Changes 5 to 9 come from differences in decimal and literal typing between the two
products; none of them changes what a query asks. Only a dialect template per product
(`sql/<product>/dialect.tpl`, row limit as `LIMIT n`) is added to the toolkit.

## Schema and load

- **Vertica:** the toolkit's `CREATE TABLE` statements with the designed projections
  (`sql/vertica/projections/`), loaded with `COPY`. The benchmark schemas are stored on
  a second partition of the same NVMe SSD through a storage policy (the first partition
  has too little free space for SF100).
- **Firebolt** (`scripts/firebolt/ddl.py`): the toolkit's tables with these changes:
  - `char(n)` / `varchar(n)` -> `text` (Firebolt has one text type; the data has no
    trailing blanks, so comparisons are unchanged);
  - `decimal(p,2)` -> `decimal(18,2)`: Firebolt keeps the precision of a decimal column
    in `SUM` and in products (the sum of a `decimal(7,2)` column is a `decimal(7,2)` and
    overflows above 99,999.99); same scale, so every value stays the same;
  - no `PRIMARY KEY` clause (Firebolt does not enforce keys); a `PRIMARY INDEX` instead
    (see above); plain `CREATE TABLE` (Firebolt Core rejects `CREATE DIMENSION TABLE`).
- Firebolt Core reads local files with `READ_CSV`, one `INSERT ... SELECT` per table, four
  tables at a time. Every field is read as text and cast to its column type
  (`infer_schema => false`): with type inference, a zip code such as `04111` was read as
  the number 4111 and lost its leading zero, which changed the answers of queries 45 and
  64. All runs in this repository use the corrected load.

## Answer check

`./tpcds.sh verify` compares the result rows of iteration 1 of two runs: text without
CHAR padding, numbers with a tolerance of 0.01 (or 1e-6 relative). A field counts as a
number only if it is written as one, so a zip code `04111` stays text and a first name
`Nan` is not read as "not a number".

| | SF1 | SF10 | SF100 |
|---|---:|---:|---:|
| identical rows, identical order | 92 | 89 | 85 |
| same rows, other order (ties in `ORDER BY`) | 4 | 5 | 4 |
| differ only in which rows reach the `LIMIT`: NULLs sort first in Vertica, last in Firebolt (ascending order) | 2 (14, 93) | 3 (14, 77, 93) | 5 (14, 50, 56, 77, 93) |
| differ only in which of several tied rows reaches the `LIMIT` | 0 | 0 | 1 (65) |
| 49: the ranks of nearly equal ratios shift by one or two places (decimal vs double precision of the ratio) | 0 | 0 | 1 |
| 17: standard deviation of a single value, NaN in Vertica, NULL in Firebolt | 1 | 1 | 1 |
| no Firebolt answer (did not finish) | 0 | 1 (38) | 2 (38, 85) |

## Firebolt: the queries that did not finish, and why

- **Query 38** (`count(*)` of the intersection of three `SELECT DISTINCT` over the three
  sales channels): Firebolt spills the distinct sets to disk until its disk guard stops
  it (SF10: 435.6 GiB spilled, peak memory 34 GiB). Vertica answers it in about 1 s at
  SF10.
- **Query 85:** the optimizer joins `customer_demographics` with itself on the marital
  status and education columns only (derived from the `OR` terms of the query) before
  joining them to `web_returns`: about 27 billion intermediate rows. It takes about 70 s
  at SF1 and 255 s at SF10. With `optimizer_mode = user_guided` (joins in the written
  order) it takes 0.08 s, but that setting rejects correlated subqueries (8 other queries
  fail), so it is not a generic setting and is not used: query 85 runs with the defaults.
  At SF100 it reaches the disk guard after about 6 minutes.
- With their rewrites (tuned track only, see [Tuned tracks](#tuned-tracks)) both finish at
  SF100, with Vertica's answers: query 38 in 0.6 s, query 85 in 406 s.

## Telemetry and network

Firebolt Core's telemetry is turned off in its configuration (`telemetry.enabled: false`,
`DO_NOT_TRACK=1`). In addition, while the container runs, `scripts/firebolt/firewall.sh`
blocks and logs every new outgoing connection of the Docker bridge (iptables rules
tagged `fbtpcds-telemetry-block`, added before the container starts and removed after
it stops). The rules with their packet counters and any logged attempt are saved in
`firewall.txt` of every Firebolt results folder. No attempt was logged in any run.

## What is measured

- **Power run:** the 99 queries one after another in one session, in query number
  order, three times; the best iteration is reported. Times are measured by the client
  (wall clock around the query, including fetching the result); the server's own time is
  saved as well (Vertica `v_monitor.query_requests`, Firebolt `engine_query_history`).
  Iteration 1 runs right after the load with an empty OS page cache.
- **Load:** data generation, load, statistics, each timed on its own.
- **Storage:** flat-file size, size in the database (Vertica: all projections; Firebolt:
  compressed tables) and the compression ratio.
- **Memory and spills:** Vertica query events and spills, Firebolt peak memory and
  spilled bytes per query.
- Monitoring data is copied into the results folder at run time; all reports are
  computed from these files only.

## How to repeat

Requirements: Ubuntu (tested on 26.04) on one machine, Vertica installed with a database
(tested with 26.3 Community Edition, single node), Docker, `sudo`, `gcc`, `make`, `git`,
`curl`, `python3`. Run as the Vertica database administrator.

```bash
git clone https://github.com/mogomo/vertica-firebolt-tpcds.git && cd vertica-firebolt-tpcds
cp config.env.example config.env        # connection, paths (WORK_DIR for the data)
SCALE=1 ITERATIONS=1 RUN_LABEL=smoke scripts/run_comparison.sh     # a few minutes per product
SCALE=10 scripts/run_comparison.sh
SCALE=100 DELETE_DATA=yes scripts/run_comparison.sh

SCALE=100 scripts/run_tuned.sh            # tuned tracks on the SF100 databases loaded above (about 2.5 h)
./tpcds.sh compare results/<vertica-sf10> results/<firebolt-sf10> results/<vertica-sf100> results/<firebolt-sf100> \
    results/<vertica-trackA> results/<firebolt-trackA> results/<vertica-trackB> results/<firebolt-trackB>   # COMPARISON.md, charts/
```

`scripts/run_tuned.sh` runs the tuned tracks on the databases the chain left loaded: for Vertica,
`./tpcds.sh tune` (the tuned design of `sql/vertica/tuned/`), a power run with the generated
queries and one with the rewritten queries (`TUNED=yes`); for Firebolt, `./tpcds.sh tune`
(the aggregating indexes of `sql/firebolt/tuned/`), a power run with the generated queries and
one with its rewritten queries (`TUNED=yes`). Same 900 s limit per query,
page cache emptied before each run. The tuned design stays in the database afterwards; the
`*_drop.sql` files remove it.

`scripts/run_comparison.sh` runs one scale factor end to end: OS settings
(`scripts/tune_os.sh`), data generation, then Vertica (projection design, schema, load,
queries, power run) and then Firebolt Core (Docker and the firewall rules, schema, load,
queries, power run; Docker stopped afterwards). `ONLY=vertica|firebolt` runs one product.
Every step has a time limit, so the chain cannot hang. The Firebolt Core image is pulled
from its official registry, pinned by digest; it is not part of this repository.

## License

[MIT](LICENSE): free to use, copy, modify and distribute, with the copyright notice; no
warranty. The TPC-DS toolkit, Vertica and Firebolt Core are under their own licenses and
are not part of this repository; Firebolt Core is used under the Elastic License 2.0.

## Repository layout

```
tpcds.sh                  entry point (PRODUCT selects scripts/<product>/)
config.env.example        settings (copy to config.env)
scripts/                  shared steps: toolkit build, data generation, load and run loops, query
                          generation, answer check, environment, report, compare, OS tuning, run timeline,
                          run_comparison.sh (one scale factor, both products)
scripts/vertica/          Vertica: client hooks, server start/stop, schema, projection design and check,
                          monitoring data, query rewrite, tune.sh (tuned design)
scripts/firebolt/         Firebolt Core: HTTP client, server start/stop (Docker), firewall rules, schema
                          conversion, load, monitoring data, query rewrite, tune.sh (aggregating indexes)
sql/vertica/              dsqgen dialect, Database Designer statements, projection designs per scale factor
sql/vertica/tuned/        tuned design (*.sql, removed again by *_drop.sql) and queries/: the 11 rewritten queries
sql/firebolt/             dsqgen dialect, engine configuration
sql/firebolt/tuned/       aggregating indexes (agg_indexes.sql, removed again by agg_indexes_drop.sql) and
                          queries/: the 11 rewrites in Firebolt syntax + 4 of its own (sf<N>/: per scale factor)
results/                  one folder per run (timings, monitoring data, environment, summary, metrics)
COMPARISON.md, charts/    side-by-side tables and charts of the published runs (./tpcds.sh compare)
BLOG.md                   the article about the results
LICENSE                   MIT license
```

## Disclaimer

**A private demonstration.** This is a private, personal demonstration. It is not part of
Rocket Software's Vertica offering and is not endorsed by Rocket Software or Firebolt. All
product names, company names and logos are the property of their respective owners and are
mentioned for reference only.

**Provided as is.** The scripts, settings, results and documents in this repository are
provided "as is", without warranty of any kind, express or implied. The author accepts no
responsibility or liability for any damage, data loss, cost or other consequence of using
them, or of any decision based on the results. The scripts change OS settings and
firewall rules, start Docker, and drop and create database schemas: run them only on a
machine set aside for testing, and read them first.

**One node, one machine.** Both products ran on a single machine, Vertica as a one-node
database and Firebolt Core as one node. Both are built to scale out over several nodes;
on a cluster, or on a server with more memory, cores and disks, both would probably show
better results than here.

**Not a TPC-DS result.** This is not an official TPC-DS benchmark result. The workload is
derived from TPC-DS: the TPC-DS toolkit is used to generate the data and the queries, but
the run rules of the TPC (throughput test, data maintenance, auditing, pricing) are not
followed, so the numbers cannot be compared with published TPC-DS results. TPC-DS is a
trademark of the Transaction Processing Performance Council. The toolkit is downloaded
from its own repository under its own license and is not part of this repository.

**One workload.** The results describe one workload (decision support, one query stream)
on one machine; other workloads and other hardware can give different results.
