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
