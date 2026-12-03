# TPC-DS on Firebolt - 20261203-1149_sf100_firebolt_trackB_tuned_queries

## Power run (99 queries, sequential)

| Iteration | Total time | Server time | Queries OK | Geomean (queries OK in all iterations) |
|---:|---:|---:|---:|---:|
| 1 | 685.6 s | 678.4 s | 99/99 | 0.672 s |
| 2 | 673.5 s | 666.3 s | 99/99 | 0.657 s |
| 3 | 652.4 s | 645.1 s | 99/99 | 0.660 s |
| best of each query | 650.0 s | | 99/99 | 0.647 s (all queries) |

Memory spills to disk (all iterations): QUERIES_SPILLED 6 (876.57 GB)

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
| Date | 2026-12-03 10:23 UTC |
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
| 1 | 0.532 | 0.328 | 0.311 | 0.311 | 100 |
| 2 | 2.814 | 3.084 | 3.074 | 2.814 | 2513 |
| 3 | 0.348 | 0.306 | 0.297 | 0.297 | 100 |
| 4 | 0.702 | 0.632 | 0.612 | 0.612 | 100 |
| 5 | 2.833 | 2.787 | 2.780 | 2.780 | 100 |
| 6 | 0.161 | 0.131 | 0.128 | 0.128 | 52 |
| 7 | 0.632 | 0.511 | 0.515 | 0.511 | 100 |
| 8 | 0.171 | 0.175 | 0.175 | 0.171 | 10 |
| 9 | 2.984 | 2.486 | 2.486 | 2.486 | 1 |
| 10 | 0.267 | 0.269 | 0.272 | 0.267 | 100 |
| 11 | 0.498 | 0.511 | 0.520 | 0.498 | 100 |
| 12 | 0.117 | 0.120 | 0.112 | 0.112 | 100 |
| 13 | 0.732 | 0.647 | 0.642 | 0.642 | 1 |
| 14 | 12.167 | 13.096 | 13.091 | 12.167 | 200 |
| 15 | 0.246 | 0.230 | 0.242 | 0.230 | 100 |
| 16 | 3.336 | 3.346 | 3.326 | 3.326 | 1 |
| 17 | 0.952 | 0.932 | 0.948 | 0.932 | 43 |
| 18 | 0.560 | 0.501 | 0.515 | 0.501 | 100 |
| 19 | 0.238 | 0.229 | 0.234 | 0.229 | 100 |
| 20 | 0.132 | 0.121 | 0.126 | 0.121 | 100 |
| 21 | 0.220 | 0.223 | 0.219 | 0.219 | 100 |
| 22 | 0.379 | 0.374 | 0.379 | 0.374 | 100 |
| 23 | 12.845 | 13.123 | 12.966 | 12.845 | 26 |
| 24 | 8.196 | 8.301 | 8.314 | 8.196 | 14 |
| 25 | 0.360 | 0.370 | 0.370 | 0.360 | 13 |
| 26 | 0.321 | 0.320 | 0.319 | 0.319 | 100 |
| 27 | 0.875 | 0.886 | 0.893 | 0.875 | 100 |
| 28 | 0.495 | 0.480 | 0.486 | 0.480 | 1 |
| 29 | 1.494 | 1.487 | 1.476 | 1.476 | 27 |
| 30 | 0.263 | 0.259 | 0.277 | 0.259 | 100 |
| 31 | 0.575 | 0.575 | 0.576 | 0.575 | 275 |
| 32 | 0.149 | 0.153 | 0.150 | 0.149 | 1 |
| 33 | 0.184 | 0.177 | 0.180 | 0.177 | 100 |
| 34 | 0.633 | 0.654 | 0.646 | 0.633 | 39938 |
| 35 | 0.410 | 0.434 | 0.424 | 0.410 | 100 |
| 36 | 1.878 | 1.867 | 1.893 | 1.867 | 100 |
| 37 | 0.260 | 0.260 | 0.266 | 0.260 | 5 |
| 38 | 0.559 | 0.556 | 0.564 | 0.556 | 1 |
| 39 | 0.730 | 0.654 | 0.690 | 0.654 | 5344 |
| 40 | 0.222 | 0.212 | 0.215 | 0.212 | 100 |
| 41 | 0.107 | 0.087 | 0.093 | 0.087 | 100 |
| 42 | 0.138 | 0.134 | 0.128 | 0.128 | 11 |
| 43 | 0.620 | 0.626 | 0.627 | 0.620 | 88 |
| 44 | 1.644 | 1.645 | 1.655 | 1.644 | 10 |
| 45 | 0.184 | 0.176 | 0.180 | 0.176 | 100 |
| 46 | 1.164 | 1.174 | 1.179 | 1.164 | 100 |
| 47 | 5.554 | 5.612 | 5.603 | 5.554 | 100 |
| 48 | 0.623 | 0.623 | 0.621 | 0.621 | 1 |
| 49 | 0.302 | 0.305 | 0.311 | 0.302 | 100 |
| 50 | 1.053 | 1.061 | 1.064 | 1.053 | 100 |
| 51 | 2.350 | 2.338 | 2.365 | 2.338 | 100 |
| 52 | 0.139 | 0.139 | 0.139 | 0.139 | 100 |
| 53 | 0.480 | 0.465 | 0.476 | 0.465 | 100 |
| 54 | 0.457 | 0.469 | 0.466 | 0.457 | 10 |
| 55 | 0.133 | 0.140 | 0.141 | 0.133 | 100 |
| 56 | 0.150 | 0.160 | 0.151 | 0.150 | 100 |
| 57 | 2.513 | 2.543 | 2.558 | 2.513 | 100 |
| 58 | 0.151 | 0.138 | 0.148 | 0.138 | 100 |
| 59 | 4.774 | 4.780 | 4.820 | 4.774 | 100 |
| 60 | 0.201 | 0.193 | 0.201 | 0.193 | 100 |
| 61 | 0.116 | 0.122 | 0.109 | 0.109 | 1 |
| 62 | 1.198 | 1.200 | 1.204 | 1.198 | 100 |
| 63 | 0.468 | 0.476 | 0.471 | 0.468 | 100 |
| 64 | 8.027 | 8.070 | 8.073 | 8.027 | 311 |
| 65 | 2.173 | 2.184 | 2.251 | 2.173 | 100 |
| 66 | 0.621 | 0.617 | 0.609 | 0.609 | 15 |
| 67 | 25.059 | 25.311 | 24.977 | 24.977 | 100 |
| 68 | 0.501 | 0.507 | 0.508 | 0.501 | 100 |
| 69 | 0.256 | 0.264 | 0.264 | 0.256 | 100 |
| 70 | 1.804 | 1.832 | 1.807 | 1.804 | 20 |
| 71 | 0.323 | 0.324 | 0.329 | 0.323 | 69886 |
| 72 | 103.610 | 109.192 | 99.736 | 99.736 | 100 |
| 73 | 0.318 | 0.310 | 0.308 | 0.308 | 170 |
| 74 | 0.549 | 0.489 | 0.481 | 0.481 | 100 |
| 75 | 2.740 | 2.680 | 2.667 | 2.667 | 100 |
| 76 | 0.960 | 0.870 | 0.907 | 0.870 | 100 |
| 77 | 0.209 | 0.205 | 0.212 | 0.205 | 100 |
| 78 | 4.212 | 4.192 | 4.201 | 4.192 | 100 |
| 79 | 1.109 | 1.106 | 1.109 | 1.106 | 100 |
| 80 | 0.704 | 0.678 | 0.682 | 0.678 | 100 |
| 81 | 0.279 | 0.269 | 0.278 | 0.269 | 100 |
| 82 | 0.681 | 0.684 | 0.692 | 0.681 | 18 |
| 83 | 0.119 | 0.128 | 0.122 | 0.119 | 100 |
| 84 | 0.238 | 0.243 | 0.241 | 0.238 | 100 |
| 85 | 435.491 | 417.591 | 405.967 | 405.967 | 50 |
| 86 | 0.460 | 0.464 | 0.472 | 0.460 | 100 |
| 87 | 0.883 | 0.912 | 0.906 | 0.883 | 1 |
| 88 | 0.262 | 0.257 | 0.254 | 0.254 | 1 |
| 89 | 0.781 | 0.761 | 0.784 | 0.761 | 100 |
| 90 | 0.585 | 0.575 | 0.563 | 0.563 | 1 |
| 91 | 0.123 | 0.121 | 0.132 | 0.121 | 30 |
| 92 | 0.126 | 0.122 | 0.124 | 0.122 | 1 |
| 93 | 1.453 | 1.423 | 1.469 | 1.423 | 100 |
| 94 | 2.075 | 1.901 | 1.925 | 1.901 | 1 |
| 95 | 1.005 | 1.003 | 1.002 | 1.002 | 1 |
| 96 | 0.092 | 0.089 | 0.097 | 0.089 | 1 |
| 97 | 1.386 | 1.325 | 1.369 | 1.325 | 1 |
| 98 | 0.231 | 0.223 | 0.235 | 0.223 | 30573 |
| 99 | 0.199 | 0.204 | 0.225 | 0.199 | 100 |
