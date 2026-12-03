# TPC-DS on Firebolt - 20261201-2117_sf10_firebolt_tuned

## Power run (99 queries, sequential)

| Iteration | Total time | Server time | Queries OK | Geomean (queries OK in all iterations) |
|---:|---:|---:|---:|---:|
| 1 | ≥ 1215.3 s | 716.1 s | 98/99 | 0.251 s |
| 2 | ≥ 1214.4 s | 307.9 s | 98/99 | 0.244 s |
| 3 | ≥ 1221.6 s | 315.2 s | 98/99 | 0.243 s |
| best of each query | ≥ 1212.7 s | | 98/99 | ≥ 0.260 s (all queries) |

Did not finish within the time limit (counted with the limit, so the totals marked ≥ are lower bounds): q38 (900 s)

Memory spills to disk (all iterations): QUERIES_SPILLED 4 (469.21 GB)

Largest memory acquired by one query: 34.4 GiB (query 38)

Total time = wall clock measured by the client around each query (includes connecting and fetching the result). Server time = execution time recorded by Firebolt itself (see `server_times.csv`).

## Data generation and load

| Step | Value |
|---|---:|
| dsdgen (22 parallel) | 59.0 s, 12.00 GB flat files |
| COPY, 4 tables in parallel | 42.0 s |
| primary keys and indexes | 0.0 s |
| none (no ANALYZE) | 0.0 s |
| Firebolt storage | 3.24 GB (compression 3.7x) |

<details><summary>Rows, load time and size per table</summary>

| Table | Rows | Load time | Flat files | Stored | Compression |
|---|---:|---:|---:|---:|---:|
| store_sales | 28,800,991 | 41.7 s | 3.97 GB | 1.28 GB | 3.1x |
| catalog_sales | 14,401,261 | 27.0 s | 3.02 GB | 0.93 GB | 3.2x |
| web_sales | 7,197,566 | 37.7 s | 1.50 GB | 0.46 GB | 3.3x |
| inventory | 133,110,000 | 19.9 s | 2.63 GB | 0.31 GB | 8.6x |
| store_returns | 2,875,432 | 2.4 s | 0.34 GB | 0.11 GB | 2.9x |
| catalog_returns | 1,439,749 | 1.3 s | 0.22 GB | 0.07 GB | 3.0x |
| web_returns | 719,217 | 2.1 s | 0.10 GB | 0.04 GB | 2.8x |
| customer | 500,000 | 1.3 s | 0.07 GB | 0.02 GB | 3.0x |
| customer_demographics | 1,920,800 | 0.6 s | 0.08 GB | 0.00 GB | 51.6x |
| customer_address | 250,000 | 0.7 s | 0.03 GB | 0.00 GB | 7.4x |
| item | 102,000 | 0.6 s | 0.03 GB | 0.01 GB | 3.9x |
| date_dim | 73,049 | 0.5 s | 0.01 GB | 0.00 GB | 13.2x |
| time_dim | 86,400 | 0.4 s | 0.01 GB | 0.00 GB | 11.5x |
| promotion | 500 | 0.3 s | 0.00 GB | 0.00 GB | 1.3x |
| household_demographics | 7,200 | 0.4 s | 0.00 GB | 0.00 GB | 10.9x |
| catalog_page | 12,000 | 0.3 s | 0.00 GB | 0.00 GB | 3.1x |
| web_page | 200 | 0.3 s | 0.00 GB | 0.00 GB | 0.8x |
| call_center | 24 | 0.4 s | 0.00 GB | 0.00 GB | 0.2x |
| store | 102 | 0.3 s | 0.00 GB | 0.00 GB | 0.5x |
| warehouse | 10 | 0.3 s | 0.00 GB | 0.00 GB | 0.1x |
| web_site | 42 | 0.4 s | 0.00 GB | 0.00 GB | 0.3x |
| reason | 45 | 0.4 s | 0.00 GB | 0.00 GB | 0.3x |
| ship_mode | 20 | 0.3 s | 0.00 GB | 0.00 GB | 0.1x |
| income_band | 20 | 0.4 s | 0.00 GB | 0.00 GB | 0.1x |

</details>

## Environment

| | |
|---|---|
| Date | 2026-12-01 19:40 UTC |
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
| Scale factor | 10 |
| Toolkit | tpcds-kit @ 5a3a817, queries generated with -QUALIFY Y (fixed spec parameters) |
| Iterations | 3, query timeout 900s |
| dsdgen jobs / load jobs | 22 / 4 tables at a time |

## Per-query times (seconds)

| Query | Iter 1 | Iter 2 | Iter 3 | Best | Rows |
|---:|---:|---:|---:|---:|---:|
| 1 | 0.145 | 0.121 | 0.118 | 0.118 | 100 |
| 2 | 0.395 | 0.374 | 0.368 | 0.368 | 2513 |
| 3 | 0.111 | 0.112 | 0.105 | 0.105 | 100 |
| 4 | 1.012 | 0.968 | 0.959 | 0.959 | 100 |
| 5 | 0.468 | 0.450 | 0.448 | 0.448 | 100 |
| 6 | 0.102 | 0.097 | 0.098 | 0.097 | 51 |
| 7 | 0.166 | 0.140 | 0.149 | 0.140 | 100 |
| 8 | 0.109 | 0.104 | 0.103 | 0.103 | 8 |
| 9 | 0.339 | 0.319 | 0.323 | 0.319 | 1 |
| 10 | 0.140 | 0.139 | 0.142 | 0.139 | 100 |
| 11 | 0.629 | 0.614 | 0.619 | 0.614 | 100 |
| 12 | 0.097 | 0.094 | 0.099 | 0.094 | 100 |
| 13 | 0.194 | 0.164 | 0.178 | 0.164 | 1 |
| 14 | 1.503 | 1.440 | 1.439 | 1.439 | 200 |
| 15 | 0.109 | 0.108 | 0.110 | 0.108 | 100 |
| 16 | 1.972 | 1.957 | 1.959 | 1.957 | 1 |
| 17 | 0.188 | 0.180 | 0.188 | 0.180 | 3 |
| 18 | 0.165 | 0.170 | 0.170 | 0.165 | 100 |
| 19 | 0.112 | 0.115 | 0.109 | 0.109 | 100 |
| 20 | 0.095 | 0.094 | 0.095 | 0.094 | 100 |
| 21 | 0.134 | 0.129 | 0.127 | 0.127 | 100 |
| 22 | 2.247 | 2.241 | 2.238 | 2.238 | 100 |
| 23 | 2.195 | 2.111 | 2.177 | 2.111 | 2 |
| 24 | 0.913 | 0.871 | 0.884 | 0.871 | 1 |
| 25 | 0.178 | 0.176 | 0.171 | 0.171 | 4 |
| 26 | 0.131 | 0.120 | 0.129 | 0.120 | 100 |
| 27 | 0.181 | 0.177 | 0.166 | 0.166 | 100 |
| 28 | 0.632 | 0.600 | 0.613 | 0.600 | 1 |
| 29 | 0.244 | 0.239 | 0.234 | 0.234 | 3 |
| 30 | 0.148 | 0.132 | 0.138 | 0.132 | 100 |
| 31 | 0.195 | 0.189 | 0.192 | 0.189 | 288 |
| 32 | 0.096 | 0.099 | 0.097 | 0.096 | 1 |
| 33 | 0.113 | 0.106 | 0.112 | 0.106 | 100 |
| 34 | 0.158 | 0.152 | 0.152 | 0.152 | 4569 |
| 35 | 0.153 | 0.151 | 0.153 | 0.151 | 100 |
| 36 | 0.267 | 0.270 | 0.266 | 0.266 | 100 |
| 37 | 0.120 | 0.119 | 0.125 | 0.119 | 3 |
| 38 | SPILL_LIMIT (limit 900) | SKIPPED (limit 900) | SKIPPED (limit 900) | > 900 | 0 |
| 39 | 0.455 | 0.413 | 0.430 | 0.413 | 1715 |
| 40 | 0.110 | 0.106 | 0.095 | 0.095 | 100 |
| 41 | 0.084 | 0.090 | 0.082 | 0.082 | 42 |
| 42 | 0.088 | 0.098 | 0.084 | 0.084 | 11 |
| 43 | 0.123 | 0.123 | 0.118 | 0.118 | 17 |
| 44 | 0.149 | 0.146 | 0.150 | 0.146 | 0 |
| 45 | 0.116 | 0.102 | 0.101 | 0.101 | 36 |
| 46 | 0.292 | 0.246 | 0.243 | 0.243 | 100 |
| 47 | 0.638 | 0.609 | 0.615 | 0.609 | 100 |
| 48 | 0.188 | 0.163 | 0.161 | 0.161 | 1 |
| 49 | 0.154 | 0.122 | 0.131 | 0.122 | 45 |
| 50 | 0.760 | 0.755 | 0.755 | 0.755 | 51 |
| 51 | 0.388 | 0.373 | 0.375 | 0.373 | 100 |
| 52 | 0.085 | 0.089 | 0.083 | 0.083 | 100 |
| 53 | 0.128 | 0.125 | 0.131 | 0.125 | 100 |
| 54 | 0.137 | 0.142 | 0.139 | 0.137 | 0 |
| 55 | 0.082 | 0.092 | 0.087 | 0.082 | 100 |
| 56 | 0.115 | 0.108 | 0.107 | 0.107 | 100 |
| 57 | 0.394 | 0.388 | 0.395 | 0.388 | 100 |
| 58 | 0.122 | 0.132 | 0.125 | 0.122 | 5 |
| 59 | 0.524 | 0.520 | 0.521 | 0.520 | 100 |
| 60 | 0.117 | 0.118 | 0.115 | 0.115 | 100 |
| 61 | 0.101 | 0.107 | 0.097 | 0.097 | 1 |
| 62 | 0.203 | 0.195 | 0.200 | 0.195 | 100 |
| 63 | 0.134 | 0.127 | 0.133 | 0.127 | 100 |
| 64 | 0.966 | 0.952 | 0.934 | 0.934 | 20 |
| 65 | 0.358 | 0.360 | 0.343 | 0.343 | 100 |
| 66 | 0.168 | 0.155 | 0.160 | 0.155 | 10 |
| 67 | 2.371 | 2.361 | 2.386 | 2.361 | 100 |
| 68 | 0.183 | 0.170 | 0.171 | 0.170 | 100 |
| 69 | 0.145 | 0.151 | 0.145 | 0.145 | 100 |
| 70 | 0.258 | 0.264 | 0.255 | 0.255 | 8 |
| 71 | 0.134 | 0.128 | 0.120 | 0.120 | 10477 |
| 72 | 26.912 | 25.517 | 25.536 | 25.517 | 100 |
| 73 | 0.131 | 0.122 | 0.121 | 0.121 | 43 |
| 74 | 0.381 | 0.378 | 0.372 | 0.372 | 100 |
| 75 | 0.398 | 0.390 | 0.389 | 0.389 | 100 |
| 76 | 0.182 | 0.182 | 0.175 | 0.175 | 100 |
| 77 | 0.120 | 0.121 | 0.119 | 0.119 | 100 |
| 78 | 0.492 | 0.483 | 0.489 | 0.483 | 100 |
| 79 | 0.202 | 0.203 | 0.205 | 0.202 | 100 |
| 80 | 0.173 | 0.161 | 0.164 | 0.161 | 100 |
| 81 | 0.133 | 0.142 | 0.137 | 0.133 | 100 |
| 82 | 0.154 | 0.151 | 0.148 | 0.148 | 10 |
| 83 | 0.107 | 0.109 | 0.104 | 0.104 | 100 |
| 84 | 0.134 | 0.118 | 0.117 | 0.117 | 100 |
| 85 | 254.750 | 256.054 | 263.299 | 254.750 | 14 |
| 86 | 0.132 | 0.127 | 0.128 | 0.127 | 100 |
| 87 | 0.523 | 0.534 | 0.527 | 0.523 | 1 |
| 88 | 0.919 | 0.916 | 0.911 | 0.911 | 1 |
| 89 | 0.158 | 0.162 | 0.157 | 0.157 | 100 |
| 90 | 0.132 | 0.140 | 0.128 | 0.128 | 1 |
| 91 | 0.101 | 0.104 | 0.104 | 0.101 | 13 |
| 92 | 0.093 | 0.092 | 0.092 | 0.092 | 1 |
| 93 | 0.214 | 0.210 | 0.213 | 0.210 | 100 |
| 94 | 0.340 | 0.319 | 0.337 | 0.319 | 1 |
| 95 | 1.154 | 1.136 | 1.114 | 1.114 | 1 |
| 96 | 0.176 | 0.173 | 0.176 | 0.173 | 1 |
| 97 | 0.205 | 0.215 | 0.213 | 0.205 | 1 |
| 98 | 0.129 | 0.124 | 0.134 | 0.124 | 15070 |
| 99 | 0.308 | 0.301 | 0.299 | 0.299 | 100 |
