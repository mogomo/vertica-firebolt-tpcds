# TPC-DS on Firebolt - 20261203-1121_sf100_firebolt_trackA_aggidx

## Power run (99 queries, sequential)

| Iteration | Total time | Server time | Queries OK | Geomean (queries OK in all iterations) |
|---:|---:|---:|---:|---:|
| 1 | ≥ 2111.0 s | 972.5 s | 97/99 | 0.721 s |
| 2 | ≥ 2100.7 s | 293.5 s | 97/99 | 0.710 s |
| 3 | ≥ 2095.1 s | 287.9 s | 97/99 | 0.709 s |
| best of each query | ≥ 2092.5 s | | 97/99 | ≥ 0.803 s (all queries) |

Did not finish within the time limit (counted with the limit, so the totals marked ≥ are lower bounds): q38 (900 s), q85 (900 s)

Memory spills to disk (all iterations): QUERIES_SPILLED 5 (851.93 GB)

Largest memory acquired by one query: 718.1 GiB (query 38)

Total time = wall clock measured by the client around each query (includes connecting and fetching the result). Server time = execution time recorded by Firebolt itself (see `server_times.csv`).

## Data generation and load

| Step | Value |
|---|---:|
| dsdgen (22 parallel) | 226.3 s, 102.46 GB flat files |
| COPY, 4 tables in parallel | 310.0 s |
| primary keys and indexes | 0.0 s |
| none (no ANALYZE) | 0.0 s |
| Firebolt storage | 30.63 GB (compression 3.3x) |
| tuned design (./tpcds.sh tune) | 133.2 s, Firebolt storage then 34.18 GB |

<details><summary>Rows, load time and size per table</summary>

| Table | Rows | Load time | Flat files | Stored | Compression |
|---|---:|---:|---:|---:|---:|
| store_sales | 287,997,024 | 302.2 s | 40.67 GB | 12.98 GB | 3.1x |
| catalog_sales | 143,997,065 | 263.2 s | 30.87 GB | 9.67 GB | 3.2x |
| web_sales | 72,001,237 | 218.5 s | 15.39 GB | 4.67 GB | 3.3x |
| inventory | 399,330,000 | 115.0 s | 8.23 GB | 0.88 GB | 9.3x |
| store_returns | 28,795,080 | 109.2 s | 3.46 GB | 1.17 GB | 2.9x |
| catalog_returns | 14,404,374 | 18.2 s | 2.26 GB | 0.76 GB | 3.0x |
| web_returns | 7,197,670 | 12.8 s | 1.05 GB | 0.37 GB | 2.8x |
| customer | 2,000,000 | 2.3 s | 0.27 GB | 0.09 GB | 3.0x |
| customer_demographics | 1,920,800 | 0.7 s | 0.08 GB | 0.00 GB | 51.6x |
| customer_address | 1,000,000 | 0.8 s | 0.11 GB | 0.01 GB | 7.5x |
| item | 204,000 | 0.9 s | 0.06 GB | 0.01 GB | 4.0x |
| date_dim | 73,049 | 0.5 s | 0.01 GB | 0.00 GB | 13.2x |
| time_dim | 86,400 | 0.4 s | 0.01 GB | 0.00 GB | 11.5x |
| promotion | 1,000 | 0.4 s | 0.00 GB | 0.00 GB | 2.1x |
| household_demographics | 7,200 | 0.3 s | 0.00 GB | 0.00 GB | 10.9x |
| catalog_page | 20,400 | 0.4 s | 0.00 GB | 0.00 GB | 3.6x |
| web_page | 2,040 | 0.4 s | 0.00 GB | 0.00 GB | 4.1x |
| call_center | 30 | 0.3 s | 0.00 GB | 0.00 GB | 0.2x |
| store | 402 | 0.3 s | 0.00 GB | 0.00 GB | 1.2x |
| warehouse | 15 | 0.4 s | 0.00 GB | 0.00 GB | 0.1x |
| web_site | 24 | 0.3 s | 0.00 GB | 0.00 GB | 0.2x |
| reason | 55 | 0.5 s | 0.00 GB | 0.00 GB | 0.3x |
| ship_mode | 20 | 0.5 s | 0.00 GB | 0.00 GB | 0.1x |
| income_band | 20 | 0.5 s | 0.00 GB | 0.00 GB | 0.1x |

</details>

## Environment

| | |
|---|---|
| Date | 2026-12-03 09:48 UTC |
| Machine | Dell Inc. Precision 3591 (laptop) |
| CPU | Intel(R) Core(TM) Ultra 7 165H - 1 socket(s), 16 cores, 22 threads, max 5000 MHz, L3 24 MiB (1 instance) |
| Memory | 61.0 GiB RAM, 8.0 GiB swap |
| Storage (database data) | 953.9G NVMe SSD (BC901 NVMe SK hynix 1024GB), ext4 |
| OS | Ubuntu 26.04.1 LTS, kernel 7.0.0-44-generic |
| Power | governor=performance, energy_perf_pref=default, platform_profile=performance, on AC=1 |
| Database | Firebolt |
| Version | 5.0.0-pre.0.20261201125223.ec67c91cfa34 |
| Deployment | Firebolt Core, 1 node, Docker image ghcr.io/firebolt-db/engine@sha256:4c4ec77396040738e23a15c127d446f05fb4cb99c2db3b62f3c590b5171048d2 |
| Engine settings | sql/firebolt/config.yaml (max_server_memory_usage 40GiB, telemetry off); result cache off; subresult cache on, cleared (CLEAR QUERY CACHE) before every query, outside the timed part; further settings: none |
| Network | telemetry off in the configuration; outgoing traffic of the container blocked by a host firewall rule during the runs (firewall.txt) |
| Tables | 24 tables, primary indexes: call_center(cc_call_center_sk) catalog_page(cp_catalog_page_sk) catalog_returns(cr_returned_date_sk, cr_item_sk) catalog_sales(cs_sold_date_sk, cs_item_sk) customer(c_customer_sk) customer_address(ca_address_sk) customer_demographics(cd_demo_sk) date_dim(d_date_sk) household_demographics(hd_demo_sk) income_band(ib_income_band_sk) inventory(inv_date_sk, inv_item_sk) item(i_item_sk) promotion(p_promo_sk) reason(r_reason_sk) ship_mode(sm_ship_mode_sk) store(s_store_sk) store_returns(sr_returned_date_sk, sr_item_sk) store_sales(ss_sold_date_sk, ss_item_sk) time_dim(t_time_sk) warehouse(w_warehouse_sk) web_page(wp_web_page_sk) web_returns(wr_returned_date_sk, wr_item_sk) web_sales(ws_sold_date_sk, ws_item_sk) web_site(web_site_sk) |

## Benchmark settings

| | |
|---|---|
| Scale factor | 100 |
| Toolkit | tpcds-kit @ 5a3a817, queries generated with -QUALIFY Y (fixed spec parameters) |
| Iterations | 3, query timeout 900s |
| dsdgen jobs / load jobs | 22 / 4 tables at a time |

## Per-query times (seconds)

| Query | Iter 1 | Iter 2 | Iter 3 | Best | Rows |
|---:|---:|---:|---:|---:|---:|
| 1 | 0.352 | 0.322 | 0.390 | 0.322 | 100 |
| 2 | 2.781 | 2.995 | 2.988 | 2.781 | 2513 |
| 3 | 0.321 | 0.298 | 0.291 | 0.291 | 100 |
| 4 | 2.309 | 2.346 | 2.261 | 2.261 | 100 |
| 5 | 3.537 | 3.721 | 3.725 | 3.537 | 100 |
| 6 | 0.156 | 0.132 | 0.127 | 0.127 | 52 |
| 7 | 0.617 | 0.515 | 0.509 | 0.509 | 100 |
| 8 | 0.158 | 0.172 | 0.167 | 0.158 | 10 |
| 9 | 2.939 | 2.484 | 2.480 | 2.480 | 1 |
| 10 | 0.254 | 0.277 | 0.269 | 0.254 | 100 |
| 11 | 1.497 | 1.550 | 1.581 | 1.497 | 100 |
| 12 | 0.118 | 0.119 | 0.122 | 0.118 | 100 |
| 13 | 0.707 | 0.642 | 0.637 | 0.637 | 1 |
| 14 | 12.315 | 13.600 | 13.394 | 12.315 | 200 |
| 15 | 0.232 | 0.241 | 0.245 | 0.232 | 100 |
| 16 | 13.275 | 13.407 | 13.371 | 13.275 | 1 |
| 17 | 0.924 | 0.934 | 0.941 | 0.924 | 43 |
| 18 | 0.566 | 0.505 | 0.487 | 0.487 | 100 |
| 19 | 0.233 | 0.237 | 0.230 | 0.230 | 100 |
| 20 | 0.130 | 0.129 | 0.138 | 0.129 | 100 |
| 21 | 0.220 | 0.216 | 0.214 | 0.214 | 100 |
| 22 | 6.804 | 6.869 | 6.852 | 6.804 | 100 |
| 23 | 27.720 | 27.675 | 27.667 | 27.667 | 26 |
| 24 | 8.385 | 8.352 | 8.226 | 8.226 | 14 |
| 25 | 0.362 | 0.374 | 0.372 | 0.362 | 13 |
| 26 | 0.310 | 0.327 | 0.303 | 0.303 | 100 |
| 27 | 0.856 | 0.884 | 0.883 | 0.856 | 100 |
| 28 | 0.471 | 0.489 | 0.439 | 0.439 | 1 |
| 29 | 1.487 | 1.470 | 1.468 | 1.468 | 27 |
| 30 | 0.262 | 0.265 | 0.267 | 0.262 | 100 |
| 31 | 0.583 | 0.568 | 0.577 | 0.568 | 275 |
| 32 | 0.146 | 0.153 | 0.155 | 0.146 | 1 |
| 33 | 0.170 | 0.183 | 0.181 | 0.170 | 100 |
| 34 | 0.629 | 0.648 | 0.644 | 0.629 | 39938 |
| 35 | 0.409 | 0.434 | 0.429 | 0.409 | 100 |
| 36 | 1.831 | 1.905 | 1.886 | 1.831 | 100 |
| 37 | 0.257 | 0.258 | 0.258 | 0.257 | 5 |
| 38 | SPILL_LIMIT (limit 900) | SKIPPED (limit 900) | SKIPPED (limit 900) | > 900 | 0 |
| 39 | 0.841 | 0.852 | 0.848 | 0.841 | 5344 |
| 40 | 0.260 | 0.204 | 0.199 | 0.199 | 100 |
| 41 | 0.097 | 0.094 | 0.101 | 0.094 | 100 |
| 42 | 0.134 | 0.128 | 0.131 | 0.128 | 11 |
| 43 | 0.608 | 0.625 | 0.624 | 0.608 | 88 |
| 44 | 1.901 | 1.663 | 1.660 | 1.660 | 10 |
| 45 | 0.178 | 0.174 | 0.174 | 0.174 | 100 |
| 46 | 1.156 | 1.168 | 1.146 | 1.146 | 100 |
| 47 | 5.584 | 5.619 | 5.617 | 5.584 | 100 |
| 48 | 0.637 | 0.617 | 0.615 | 0.615 | 1 |
| 49 | 0.362 | 0.312 | 0.308 | 0.308 | 100 |
| 50 | 8.242 | 8.231 | 8.247 | 8.231 | 100 |
| 51 | 2.327 | 2.339 | 2.352 | 2.327 | 100 |
| 52 | 0.136 | 0.136 | 0.139 | 0.136 | 100 |
| 53 | 0.467 | 0.471 | 0.467 | 0.467 | 100 |
| 54 | 0.575 | 0.452 | 0.454 | 0.452 | 10 |
| 55 | 0.139 | 0.138 | 0.126 | 0.126 | 100 |
| 56 | 0.147 | 0.149 | 0.152 | 0.147 | 100 |
| 57 | 2.538 | 2.563 | 2.535 | 2.535 | 100 |
| 58 | 0.157 | 0.146 | 0.150 | 0.146 | 100 |
| 59 | 4.756 | 4.772 | 4.799 | 4.756 | 100 |
| 60 | 0.195 | 0.198 | 0.200 | 0.195 | 100 |
| 61 | 0.125 | 0.123 | 0.127 | 0.123 | 1 |
| 62 | 1.211 | 1.220 | 1.196 | 1.196 | 100 |
| 63 | 0.473 | 0.472 | 0.471 | 0.471 | 100 |
| 64 | 8.047 | 8.037 | 8.061 | 8.037 | 311 |
| 65 | 2.181 | 2.208 | 2.186 | 2.181 | 100 |
| 66 | 0.630 | 0.604 | 0.586 | 0.586 | 15 |
| 67 | 24.796 | 24.947 | 24.948 | 24.796 | 100 |
| 68 | 0.508 | 0.497 | 0.500 | 0.497 | 100 |
| 69 | 0.261 | 0.272 | 0.259 | 0.259 | 100 |
| 70 | 1.780 | 1.808 | 1.795 | 1.780 | 20 |
| 71 | 0.364 | 0.326 | 0.343 | 0.326 | 69886 |
| 72 | 111.001 | 100.100 | 95.080 | 95.080 | 100 |
| 73 | 0.306 | 0.314 | 0.309 | 0.306 | 170 |
| 74 | 1.898 | 1.831 | 1.833 | 1.831 | 100 |
| 75 | 2.715 | 2.623 | 2.652 | 2.623 | 100 |
| 76 | 0.938 | 0.791 | 0.790 | 0.790 | 100 |
| 77 | 0.198 | 0.213 | 0.215 | 0.198 | 100 |
| 78 | 4.168 | 4.204 | 4.186 | 4.168 | 100 |
| 79 | 1.109 | 1.099 | 1.101 | 1.099 | 100 |
| 80 | 0.678 | 0.681 | 0.676 | 0.676 | 100 |
| 81 | 0.275 | 0.273 | 0.278 | 0.273 | 100 |
| 82 | 0.670 | 0.679 | 0.676 | 0.670 | 18 |
| 83 | 0.126 | 0.115 | 0.118 | 0.115 | 100 |
| 84 | 0.232 | 0.239 | 0.246 | 0.232 | 100 |
| 85 | SPILL_LIMIT (limit 900) | SKIPPED (limit 900) | SKIPPED (limit 900) | > 900 | 0 |
| 86 | 0.485 | 0.474 | 0.477 | 0.474 | 100 |
| 87 | 0.885 | 0.875 | 0.885 | 0.875 | 1 |
| 88 | 0.267 | 0.246 | 0.230 | 0.230 | 1 |
| 89 | 0.776 | 0.792 | 0.793 | 0.776 | 100 |
| 90 | 0.641 | 0.573 | 0.566 | 0.566 | 1 |
| 91 | 0.127 | 0.123 | 0.126 | 0.123 | 30 |
| 92 | 0.122 | 0.124 | 0.132 | 0.122 | 1 |
| 93 | 1.454 | 1.473 | 1.458 | 1.454 | 100 |
| 94 | 2.147 | 1.885 | 1.884 | 1.884 | 1 |
| 95 | 11.836 | 11.827 | 11.826 | 11.826 | 1 |
| 96 | 0.086 | 0.092 | 0.093 | 0.086 | 1 |
| 97 | 1.325 | 1.362 | 1.351 | 1.325 | 1 |
| 98 | 0.217 | 0.229 | 0.230 | 0.217 | 30573 |
| 99 | 0.194 | 0.207 | 0.191 | 0.191 | 100 |
