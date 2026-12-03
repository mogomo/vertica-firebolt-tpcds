# Vertica vs Firebolt: 99 TPC-DS Queries on One Machine, Measured

## 01 - Firebolt

Firebolt is a cloud data warehouse built for speed: fast analytics on large data, and data applications that need answers in well under a second. Storage and compute are separate: the data sits in compressed columnar files, and engines of the size a workload needs run the queries.

Each table is sorted by a primary index, a sparse index that lets a query skip every block of data it does not need. The engine is vectorized and multi-threaded, so a single query uses every core of the machine. And Firebolt offers aggregating indexes: pre-aggregated copies of a table, kept up to date on every insert, that the optimizer uses by itself whenever a query asks for those totals. In this test its caches were off or cleared before every query, so each query did all of its work.

The same engine is available as Firebolt Core, a free, self-hosted edition that runs in a container or as a single program. That makes a fair test possible: the same machine, the same data, the same queries, and the same procedure for both systems.

## 02 - Vertica

Vertica is a columnar, massively parallel SQL database, built for analytics: large scans, joins and aggregations across billions of rows, spread over many nodes.

Vertica stores data as projections: sorted, encoded and compressed copies of a table. One table can have several projections, each sorted for a different kind of query, and the optimizer picks the one that serves a query best. The Database Designer builds them from the queries and a sample of the data. Live aggregate projections keep totals that are updated with every load, Vertica's counterpart to Firebolt's aggregating indexes.

Each column gets an encoding chosen for its data, so a query reads fewer bytes from disk. Resource pools divide memory between workloads, and here one pool gave the benchmark about two thirds of it. Vertica also runs machine learning, time series and geospatial functions in SQL, next to the data.

Vertica runs with storage on each node, or in Eon mode, with shared storage and separate compute. In this test, like Firebolt Core, it ran as a single node.

## 03 - The benchmark

The question: with the same machine and data, which system answers a full analytic workload better, and what does each gain from expert tuning?

The workload is TPC-DS, the industry's decision-support benchmark: a retailer's data warehouse with ninety-nine queries, about a hundred gigabytes and nearly a billion rows.

Each system ran alone on the same machine, with about forty gigabytes of memory. It ran the ninety-nine queries in a row, three times; the best round counts, at most nine hundred seconds per query, and the answers were compared row by row. Then each was tuned for the queries it lost, in the same two steps.

We made it hard for Vertica on purpose: it is built to scale out, and each node adds speed. Here it ran as one node, on one modest machine. If it leads here, it leads with the least hardware it will ever get.

## 04 - The power run

First, each system as it comes, at scale factor one hundred, replayed from the recorded run. Firebolt starts faster, and finishes most of the early queries before Vertica does. Then it reaches query thirty-eight, and stops. Firebolt spills its intermediate data to disk until its own guard ends the query, to keep the disk from filling up.

Vertica answers all ninety-nine queries, in six hundred and sixty-one seconds. Firebolt does not finish two, and even counting them at the nine-hundred-second limit, its total is at least two thousand one hundred and thirty seconds, more than three times Vertica's. At scale factor ten, the picture is the same. The first verdict: for the whole workload, Vertica is clearly ahead.

## 05 - Query by query

But is Firebolt faster on individual queries? On most of them, the two systems are close: sixty-two of the ninety-nine finish within one and a half seconds of each other. Of the rest, Firebolt is clearly faster on twenty-six, Vertica on eleven. And on the largest scans and aggregations Firebolt wins by a wide margin: query four took sixty-seven seconds on Vertica and seven on Firebolt. Its typical query is faster too.

So why is its total so much higher? Three queries, thirty-eight, eighty-five and seventy-two, cost Firebolt more than all the other ninety-six together. Vertica answers those three in fifteen seconds.

## 06 - Why

The profiles show why. Firebolt loses on planning and on very large sets. For query eighty-five, its optimizer joins a two-million-row table with itself before the join that filters it: about twenty-seven billion rows. For query thirty-eight, the distinct sets do not fit in memory.

Vertica loses time in large aggregations that spill to disk, in grouping by wide text columns such as customer names where a key would do, and in date-range queries that read every row, because the designed projection is sorted by store, not by date.

## 07 - Tuned design

Can tuning close the gaps? Each system was tuned for the queries it lost, starting from its profiles. Vertica got live aggregate projections and re-sorted copies of its largest tables. Firebolt got six aggregating indexes, three of them for small reports it was losing. The queries stayed exactly the same, and each optimizer decided by itself what to use.

Firebolt's optimizer used its indexes in nine queries: query eighty-eight went from almost nine seconds to a fifth of a second. Vertica's optimizer used the new projections only in parts of two queries, because the generated queries group by customer names, not by the keys the projections hold. Yet for both, the total barely moved. Firebolt again stalled on queries thirty-eight and eighty-five, until its guard stopped them. Six hundred and forty-six seconds for Vertica, still more than two thousand for Firebolt.

## 08 - Rewritten queries

The second step is the one an expert takes: rewrite the slow queries so they use the design, with the same answers. Eleven queries were rewritten for Vertica: totals per customer key instead of per name, date filters on the keys, one pass instead of a self-join. Firebolt ran the same eleven, plus four rewrites of its own problem queries.

On Vertica this changed everything. Query four went from sixty-seven seconds to two, query ninety-five from forty-one to under two, and the whole workload fell to three hundred and forty-seven seconds. On Firebolt, query thirty-eight now finished in under a second. But query eighty-five still took four hundred and six seconds, where Vertica needs three.

Both systems now answered all ninety-nine queries. Vertica in three hundred and forty-seven seconds, Firebolt in six hundred and fifty-two, almost twice as long, while Firebolt kept the faster typical query.

## 09 - The verdict

So, what did we find? Vertica answered every query, in every round, with the lower total each time: a third of Firebolt's as delivered, about half of it with both systems fully tuned, with no query over seventy seconds. Its strength is predictability.

Firebolt's engine is faster on the typical query, it loads faster and stores the data in less space, and its indexes are cheap to build. Its risk is the outlier: a few queries with a hard plan cost it more than all the others together.

These are minimum numbers for Vertica: one node, on one machine. More nodes and more memory add capacity. As always, the right choice depends on the workload, so measure your own.

## 10 - Reproducing the results

Everything is in the public GitHub repository vertica-firebolt-tpcds, linked below: every script, result and chart, every query change, projection and index, so each number here can be reproduced on your own hardware.
