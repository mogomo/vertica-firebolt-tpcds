# TPC-DS on Firebolt - 20261201-2149_sf100_firebolt_tuned

## Power run (99 queries, sequential)

| Iteration | Total time | Server time | Queries OK | Geomean (queries OK in all iterations) |
|---:|---:|---:|---:|---:|
| 1 | ≥ 2154.8 s | 1318.1 s | 97/99 | 0.839 s |
| 2 | ≥ 2130.2 s | 323.2 s | 97/99 | 0.822 s |
| 3 | ≥ 2131.8 s | 321.1 s | 97/99 | 0.821 s |
| best of each query | ≥ 2126.5 s | | 97/99 | ≥ 0.931 s (all queries) |

Did not finish within the time limit (counted with the limit, so the totals marked ≥ are lower bounds): q38 (900 s), q85 (900 s)

Memory spills to disk (all iterations): QUERIES_SPILLED 5 (953.44 GB)

Largest memory acquired by one query: 105.6 GiB (query 72)

Total time = wall clock measured by the client around each query (includes connecting and fetching the result). Server time = execution time recorded by Firebolt itself (see `server_times.csv`).

## Data generation and load

| Step | Value |
|---|---:|
| dsdgen (22 parallel) | 226.3 s, 102.46 GB flat files |
| COPY, 4 tables in parallel | 310.0 s |
| primary keys and indexes | 0.0 s |
| none (no ANALYZE) | 0.0 s |
| Firebolt storage | 30.63 GB (compression 3.3x) |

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
| Date | 2026-12-01 20:23 UTC |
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
| 1 | 0.414 | 0.326 | 0.330 | 0.326 | 100 |
| 2 | 2.810 | 3.055 | 3.038 | 2.810 | 2513 |
| 3 | 0.309 | 0.293 | 0.293 | 0.293 | 100 |
| 4 | 7.318 | 7.780 | 7.727 | 7.318 | 100 |
| 5 | 3.549 | 3.685 | 3.625 | 3.549 | 100 |
| 6 | 0.157 | 0.122 | 0.122 | 0.122 | 52 |
| 7 | 0.548 | 0.491 | 0.486 | 0.486 | 100 |
| 8 | 0.181 | 0.180 | 0.173 | 0.173 | 10 |
| 9 | 2.723 | 2.472 | 2.450 | 2.450 | 1 |
| 10 | 0.264 | 0.278 | 0.264 | 0.264 | 100 |
| 11 | 4.415 | 4.590 | 4.546 | 4.415 | 100 |
| 12 | 0.115 | 0.107 | 0.118 | 0.107 | 100 |
| 13 | 0.677 | 0.623 | 0.616 | 0.616 | 1 |
| 14 | 13.630 | 13.519 | 13.526 | 13.519 | 200 |
| 15 | 0.234 | 0.246 | 0.229 | 0.229 | 100 |
| 16 | 13.242 | 13.361 | 13.385 | 13.242 | 1 |
| 17 | 0.933 | 0.925 | 0.930 | 0.925 | 43 |
| 18 | 0.503 | 0.490 | 0.471 | 0.471 | 100 |
| 19 | 0.226 | 0.229 | 0.237 | 0.226 | 100 |
| 20 | 0.125 | 0.127 | 0.125 | 0.125 | 100 |
| 21 | 0.217 | 0.218 | 0.212 | 0.212 | 100 |
| 22 | 6.867 | 6.857 | 6.853 | 6.853 | 100 |
| 23 | 36.786 | 37.115 | 37.173 | 36.786 | 26 |
| 24 | 8.268 | 8.228 | 8.363 | 8.228 | 14 |
| 25 | 0.360 | 0.366 | 0.375 | 0.360 | 13 |
| 26 | 0.307 | 0.312 | 0.300 | 0.300 | 100 |
| 27 | 0.853 | 0.857 | 0.846 | 0.846 | 100 |
| 28 | 5.415 | 5.417 | 5.425 | 5.415 | 1 |
| 29 | 1.478 | 1.482 | 1.448 | 1.448 | 27 |
| 30 | 0.264 | 0.273 | 0.263 | 0.263 | 100 |
| 31 | 0.586 | 0.575 | 0.569 | 0.569 | 275 |
| 32 | 0.149 | 0.141 | 0.146 | 0.141 | 1 |
| 33 | 0.175 | 0.172 | 0.175 | 0.172 | 100 |
| 34 | 0.641 | 0.632 | 0.631 | 0.631 | 39938 |
| 35 | 0.434 | 0.456 | 0.434 | 0.434 | 100 |
| 36 | 1.881 | 1.885 | 1.878 | 1.878 | 100 |
| 37 | 0.262 | 0.254 | 0.255 | 0.254 | 5 |
| 38 | SPILL_LIMIT (limit 900) | SKIPPED (limit 900) | SKIPPED (limit 900) | > 900 | 0 |
| 39 | 0.828 | 0.817 | 0.811 | 0.811 | 5344 |
| 40 | 0.250 | 0.203 | 0.198 | 0.198 | 100 |
| 41 | 0.095 | 0.096 | 0.098 | 0.095 | 100 |
| 42 | 0.121 | 0.124 | 0.132 | 0.121 | 11 |
| 43 | 0.593 | 0.611 | 0.612 | 0.593 | 88 |
| 44 | 1.838 | 1.654 | 1.629 | 1.629 | 10 |
| 45 | 0.193 | 0.170 | 0.176 | 0.170 | 100 |
| 46 | 1.094 | 1.149 | 1.147 | 1.094 | 100 |
| 47 | 5.229 | 5.605 | 5.618 | 5.229 | 100 |
| 48 | 0.631 | 0.619 | 0.614 | 0.614 | 1 |
| 49 | 0.380 | 0.304 | 0.308 | 0.304 | 100 |
| 50 | 7.748 | 8.223 | 8.252 | 7.748 | 100 |
| 51 | 2.327 | 2.342 | 2.346 | 2.327 | 100 |
| 52 | 0.133 | 0.131 | 0.136 | 0.131 | 100 |
| 53 | 0.463 | 0.471 | 0.467 | 0.463 | 100 |
| 54 | 0.519 | 0.452 | 0.464 | 0.452 | 10 |
| 55 | 0.134 | 0.132 | 0.142 | 0.132 | 100 |
| 56 | 0.157 | 0.149 | 0.151 | 0.149 | 100 |
| 57 | 2.552 | 2.539 | 2.544 | 2.539 | 100 |
| 58 | 0.157 | 0.146 | 0.147 | 0.146 | 100 |
| 59 | 4.753 | 4.761 | 4.758 | 4.753 | 100 |
| 60 | 0.209 | 0.190 | 0.192 | 0.190 | 100 |
| 61 | 0.125 | 0.126 | 0.123 | 0.123 | 1 |
| 62 | 1.214 | 1.201 | 1.213 | 1.201 | 100 |
| 63 | 0.466 | 0.471 | 0.471 | 0.466 | 100 |
| 64 | 8.088 | 8.030 | 8.045 | 8.030 | 311 |
| 65 | 2.188 | 2.181 | 2.183 | 2.181 | 100 |
| 66 | 0.664 | 0.596 | 0.587 | 0.587 | 15 |
| 67 | 24.919 | 24.848 | 25.071 | 24.848 | 100 |
| 68 | 0.514 | 0.513 | 0.485 | 0.485 | 100 |
| 69 | 0.235 | 0.238 | 0.235 | 0.235 | 100 |
| 70 | 1.776 | 1.772 | 1.782 | 1.772 | 20 |
| 71 | 0.344 | 0.319 | 0.318 | 0.318 | 69886 |
| 72 | 117.849 | 91.774 | 93.356 | 91.774 | 100 |
| 73 | 0.299 | 0.316 | 0.306 | 0.299 | 170 |
| 74 | 2.357 | 2.370 | 2.393 | 2.357 | 100 |
| 75 | 2.615 | 2.628 | 2.635 | 2.615 | 100 |
| 76 | 0.948 | 0.805 | 0.765 | 0.765 | 100 |
| 77 | 0.209 | 0.200 | 0.202 | 0.200 | 100 |
| 78 | 4.183 | 4.244 | 4.216 | 4.183 | 100 |
| 79 | 1.092 | 1.100 | 1.114 | 1.092 | 100 |
| 80 | 0.685 | 0.664 | 0.656 | 0.656 | 100 |
| 81 | 0.257 | 0.263 | 0.275 | 0.257 | 100 |
| 82 | 0.679 | 0.688 | 0.685 | 0.679 | 18 |
| 83 | 0.113 | 0.118 | 0.120 | 0.113 | 100 |
| 84 | 0.243 | 0.234 | 0.235 | 0.234 | 100 |
| 85 | SPILL_LIMIT (limit 900) | SKIPPED (limit 900) | SKIPPED (limit 900) | > 900 | 0 |
| 86 | 0.467 | 0.468 | 0.465 | 0.465 | 100 |
| 87 | 3.777 | 4.146 | 4.155 | 3.777 | 1 |
| 88 | 8.599 | 8.953 | 8.917 | 8.599 | 1 |
| 89 | 0.804 | 0.794 | 0.796 | 0.794 | 100 |
| 90 | 0.587 | 0.556 | 0.554 | 0.554 | 1 |
| 91 | 0.122 | 0.120 | 0.118 | 0.118 | 30 |
| 92 | 0.122 | 0.116 | 0.119 | 0.116 | 1 |
| 93 | 1.479 | 1.464 | 1.461 | 1.461 | 100 |
| 94 | 2.060 | 1.883 | 1.870 | 1.870 | 1 |
| 95 | 11.790 | 11.783 | 11.716 | 11.716 | 1 |
| 96 | 1.164 | 1.175 | 1.178 | 1.164 | 1 |
| 97 | 1.370 | 1.376 | 1.370 | 1.370 | 1 |
| 98 | 0.223 | 0.226 | 0.224 | 0.223 | 30573 |
| 99 | 2.438 | 2.437 | 2.432 | 2.432 | 100 |
