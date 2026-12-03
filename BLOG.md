# Vertica and Firebolt on TPC-DS: one machine, 99 queries, measured

Firebolt is a cloud data warehouse built for fast analytics, and its engine is also available as **Firebolt Core**,
a free self-hosted edition. That makes a fair, repeatable comparison with Vertica possible on
identical hardware: the same machine, the same data, the same 99 decision-support queries of the TPC-DS workload,
the same procedure. This article reports what we measured, why each product won where it won, and what tuning
changed when each product was tuned in the same two steps. Every number comes from the results folders of the public repository, and every step can be repeated
with one script.

## The two systems

**Firebolt** stores tables in compressed columnar files sorted by a *primary index* (a sparse index that lets a
query skip whole blocks), runs queries on a vectorized, multi-threaded engine, and offers *aggregating indexes*:
pre-aggregated copies of a table that the optimizer uses automatically and keeps up to date on every insert.
Firebolt Core runs the same engine as the managed service, in a Docker container or as a single binary, on one node
or a cluster, under the Elastic License 2.0.

**Vertica** is a columnar, massively parallel SQL database. Data is stored as *projections*: sorted, encoded and
compressed copies of a table, designed for the queries by the Database Designer; *live aggregate projections* keep
pre-aggregated results that are updated with every load. Vertica scales out over many nodes; here it ran as a
single node, like Firebolt Core.

## How we tested

- One laptop-class workstation: 22 CPU threads, 64 GB of memory, one NVMe SSD, Ubuntu 26.04. Only one database
  ran at a time; the operating system's page cache was emptied before each product's load and run.
- The TPC-DS toolkit generated the data (scale factors 10 and 100: 12 GB and 102 GB of flat files, close to one
  billion rows at SF100) and the 99 queries with the qualification parameters, so both products ran the same SQL.
  Each product only got the syntax changes it needs to accept a query and compute the same answer (Firebolt: 62 of
  the 99 queries, mostly decimal and division typing; Vertica: 20), all listed in the repository.
- About 40 GB of memory and all 22 threads for each product. Vertica: the Database Designer's projections, a
  resource pool, statistics. Firebolt: a primary index on every table, its result cache off and its subresult cache
  cleared before every query, telemetry off and, to be sure, its outgoing network traffic blocked during the runs
  (no connection attempt was ever logged).
- Power run: the 99 queries in a row, three times; the best iteration counts. Every query had the same limit of 900
  seconds; a query that hit it, or that Firebolt stopped because spilling would have filled its disk, counts with
  900 seconds and makes the total a lower bound (shown as ≥).
- The answers were compared row by row between the products at SF1, SF10 and SF100. They match, apart from the
  order of NULLs at a LIMIT, ties, and one standard deviation of a single value (NaN in Vertica, NULL in Firebolt).
  The check found one real problem on the way: Firebolt's CSV reader had inferred zip codes as numbers and
  dropped their leading zeros; with type inference off, all Firebolt runs were repeated.

## Results: the baseline

| SF100 | Vertica | Firebolt |
|---|---:|---:|
| Queries finished | **99 / 99** | 97 / 99 |
| Best iteration, 99 queries | **660.8 s** | ≥ 2,130.2 s |
| Geometric mean per query | 1.34 s | **≥ 0.93 s** |
| Queries where it was faster by more than 1.5 s | 11 | **26** |
| Queries within 1.5 s of each other | 62 | |
| Load (COPY / INSERT) | 443.6 s | **310.0 s** |
| Size in the database | 39.2 GB | **30.6 GB** |

At SF10 the picture is the same: Vertica 94.8 s for the whole run with every query finished, Firebolt ≥ 1,214.4 s
with one query unfinished; Firebolt clearly faster (by more than 1.5 s) on 14 queries, Vertica on 3, and 82 within
1.5 s of each other.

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
finished all 99.

![SF100 baseline, per query](charts/sf100_ratio_baseline.svg)

*SF100, baseline. One bar per query (1 to 99): up and blue where Vertica is faster, down and orange where Firebolt is faster; the taller the bar, the more times faster (log scale); a very short bar means about the same time. A pale bar with a dashed outline: a query Firebolt stopped itself (not enough free disk for its temporary data); the note above it says how long it ran and Vertica's time.*

The two summary numbers point in opposite directions, and both are true:

- **Firebolt is faster on more queries**, and on the largest ones by a wide margin: query 4 took 66.8 s on Vertica
  and 7.3 s on Firebolt, query 78 65.8 s against 4.2 s. Without the three queries discussed next, the SF100 totals
  are 642 s for Vertica and 235 s for Firebolt.
- **Vertica finishes everything.** Firebolt lost its total on three queries. Query 38 (customers who bought in all
  three channels) made Firebolt spill to disk until its own guard stopped it (queries 38 and 85 together: 318 GB
  of temporary files per iteration); Vertica answers it in 7.8 s. Query 85 is planned with a join of a 1.9-million-row table with itself before the filtering join, about
  27 billion rows; Vertica needs 2.9 s. Query 72 took Firebolt 92 s, Vertica 4.2 s.

Where the time goes was measured, not guessed. Vertica's profiles of the queries it lost show large hash
aggregations over tens of millions of groups that spill to disk (288 spill events per iteration at SF100), grouping
by wide text columns where a key would do, and date-range queries reading every row of `store_sales`, because the
designed projection that covers most of its columns is sorted by store first. On the shortest queries, a fixed cost
outside the database decides: about 0.025 s per query for Vertica's client against 0.065 s for Firebolt's HTTP
interface. Firebolt's weak spots are planning (queries 85 and 72) and very large distinct sets (query 38).

## Tuned for the workload

A baseline shows what each product does with its standard setup. Both products also offer ways to tune for known
queries, so each product was then tuned for the queries it lost, in the same two steps, and ran the 99 queries again.

**Step 1: a tuned physical design, same queries.** Each product's slow queries were profiled first (Vertica with
`qprof`, Firebolt with `EXPLAIN (ANALYZE)`), and each got the structures it offers for precomputing work:

- **Vertica:** live aggregate projections that keep per-customer, per-day totals of exactly the expressions that
  queries 4, 11, 14, 23 and 74 sum, plus re-sorted projections: full copies of `store_sales` and `catalog_sales`
  sorted by date, and narrow copies of the three sales tables sorted by item and customer. Built in 339 s; the
  database grows from 39.2 to 77.9 GB.
- **Firebolt:** six aggregating indexes: one per sales table per customer and day (for the same queries as
  Vertica's live aggregate projections), and three for the small reports it lost, which read `store_sales` or
  `catalog_sales` again and again for a few totals (queries 28, 88, 99). Built in 133 s; the database grows from
  30.6 to 34.2 GB. Three more candidates were measured and dropped: two the optimizer did not use, one it used but
  that made its query slower.

The query text stays the same; each optimizer decides by itself when to use the new structures. Firebolt's
optimizer used them in nine queries: query 88 went from 8.6 s to 0.2 s, query 87 from 3.8 s to 0.9 s, query 4 from
7.3 s to 2.3 s. Vertica's optimizer used its live aggregate projections only in parts of queries 4 and 11: it uses
one only when the grouping and the aggregates of a query block can be answered from it, and the generated queries
group by customer names and other text columns. For both products the total barely moved: Vertica 660.8 → 645.9 s,
Firebolt ≥ 2,130.2 → ≥ 2,095.1 s, because queries 38 and 85 still did not finish.

**Step 2: rewritten queries.** The second step is the one an expert would take: rewrite the slow queries so they
use the design, with the same answers. Eleven queries were rewritten for the queries Vertica lost: totals per
customer key instead of per customer name, the date filter applied to the date keys, an aggregation before the join
instead of after it, one pass over `web_sales` instead of a join of the table with itself; three of them name the
projection to use in a hint. Firebolt ran the same eleven rewrites in its own syntax, plus four rewrites of the
queries it lost: query 38 as one pass with a count of channels instead of two `INTERSECT`s, query 16 with one row per
order instead of a self-join, query 50 with the month's returns found first, and query 85 with each return joined
with its own demographics rows first.

| SF100, 99 queries, best of 3 iterations | Vertica | Firebolt |
|---|---:|---:|
| Baseline | **660.8 s** | ≥ 2,130.2 s |
| Tuned design, same queries | **645.9 s** | ≥ 2,095.1 s |
| Tuned design + rewritten queries | **346.6 s** (11 rewritten) | 652.4 s (15 rewritten) |
| Queries finished: baseline / tuned / rewritten | **99 / 99 / 99** | 97 / 97 / 99 |
| Geometric mean: baseline / tuned / rewritten | 1.34 / 1.32 / 1.07 s | **≥ 0.93 / ≥ 0.80 / 0.65 s** |
| Faster by more than 1.5 s: baseline / tuned / rewritten | 11 / 8 / 7 | **26 / 26 / 22** |
| Time to build the tuned design | 339.0 s | **133.2 s** |
| Size with the tuned design | 77.9 GB | **34.2 GB** |

![SF100: baseline and tuned](charts/sf100_tracks_power_run.svg)

*Total time of the 99 queries in each step: baseline, tuned design, tuned design + rewritten queries. Lower is better. A pale bar with a dashed outline: the total includes queries Firebolt stopped itself (not enough free disk for its temporary data), each counted as 900 s, so the real total is higher (≥); the note above the bar names them.*

On Vertica the rewrites changed everything: the eleven queries went from 422.8 s to 110.1 s, query 4 from 66.8 s to
2.0 s, query 95 from 41.0 s to 1.6 s, and the total fell to 346.6 s. On Firebolt the same eleven rewrites mattered
less, because most of those queries were already fast there (query 95: 11.7 → 1.0 s, query 22: 6.9 → 0.4 s), and its
own four rewrites made queries 38 and 85 finish for the first time, with exactly Vertica's answers: query 38 in
0.6 s, query 85 in 406 s. That one query still takes Firebolt longer than 98 queries together: the rewrite fixes its
join order only in part (Vertica: 2.9 s). With query 72 (100 s; Vertica 4.3 s), it keeps Firebolt's total at
652.4 s, almost twice Vertica's 346.6 s, while Firebolt keeps the lower geometric mean (0.65 s against 1.07 s).

![SF100: both products fully tuned, per query](charts/sf100_ratio_tuned_queries.svg)

*SF100, both fully tuned (every query finished on both). One bar per query (1 to 99): up and blue where Vertica is faster, down and orange where Firebolt is faster; the taller the bar, the more times faster (log scale); a very short bar means about the same time.*

Two of Vertica's rewritten queries are still faster on Firebolt: queries 75 and 78 join each sales table with its
returns table over several years of sales before they aggregate, and Firebolt's engine runs these large joins
several times faster.

## What it means for Vertica users

- **Predictability is Vertica's strongest result here.** Vertica answered all 99 queries at both scale factors and
  in every tuning round, with at most 38 GiB of memory for any query and no query over 70 s. It has the lower total
  in every round: a third of Firebolt's with the standard setup, about half of it with both products fully tuned.
- **On the typical query, Firebolt's engine is faster.** Its geometric mean is lower in every round, and it clearly
  wins more queries, among them most of the large scans, joins and aggregations. Vertica teams should expect that a
  well-configured Firebolt answers many individual dashboard-style queries faster.
- **Firebolt's risk is the outlier.** A few queries with a hard join order or very large intermediate sets cost it
  more than everything else together: two never finished without rewrites, and one still takes 406 s with its
  rewrite. Finding and rewriting such queries is part of running Firebolt.
- **Vertica's performance comes from the physical design and from queries that use it.** Its optimizer uses a
  projection or a live aggregate projection only when the query matches it; written for the design, five of the
  slowest queries became 11 to 33 times faster. Profiling the slow queries (where they spill, which projection they
  read, what they group by) is where the gains are, and the method is in the repository.
- **Each tuning has a cost.** Vertica's tuned design took 339 s to build and doubled its storage; Firebolt's indexes
  took 133 s and 3.6 GB. Rewrites, for either product, change query text that a BI tool may generate.

## Repeat it

Everything is in the repository: the scripts that build the toolkit, generate the data and the queries, load both
products, run, check the answers and draw the charts; the projection designs, the aggregating indexes and the
rewritten queries; every results folder. On a machine with Vertica and Docker installed, one command runs a scale
factor end to end, and a second one the tuned rounds:

```bash
SCALE=100 DELETE_DATA=yes scripts/run_comparison.sh
SCALE=100 scripts/run_tuned.sh
```

*This is not an official TPC-DS result: the toolkit is used for data and queries, but not the TPC's full run rules.
One machine, one node per product, one query stream; other hardware, cluster sizes and workloads can give different
results. Firebolt Core is used under the Elastic License 2.0 and is not part of the repository.*
