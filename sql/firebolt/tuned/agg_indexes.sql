-- Firebolt tuned physical design (track A, same SQL): one aggregating index per sales table, per customer and sales day,
-- with the aggregates of queries 4, 11 (sums, in the exact form of the Firebolt query text), 74 (max) and 23 (sum); the
-- automatic COUNT(*) gives the distinct (customer, day) pairs of query 38. The counterpart of the Vertica live aggregate
-- projections in sql/vertica/tuned/. agg_indexes_drop.sql removes them.
CREATE AGGREGATING INDEX IF NOT EXISTS ss_agg_cust_day ON store_sales (ss_customer_sk, ss_sold_date_sk,
  sum(cast(((ss_ext_list_price-ss_ext_wholesale_cost-ss_ext_discount_amt)+ss_ext_sales_price) as double precision) /2),
  sum(ss_ext_list_price-ss_ext_discount_amt), max(ss_net_paid), sum(ss_quantity*ss_sales_price));
CREATE AGGREGATING INDEX IF NOT EXISTS cs_agg_cust_day ON catalog_sales (cs_bill_customer_sk, cs_sold_date_sk,
  sum((cast(((cs_ext_list_price-cs_ext_wholesale_cost-cs_ext_discount_amt)+cs_ext_sales_price) as double precision) /2) ));
CREATE AGGREGATING INDEX IF NOT EXISTS ws_agg_cust_day ON web_sales (ws_bill_customer_sk, ws_sold_date_sk,
  sum((cast(((ws_ext_list_price-ws_ext_wholesale_cost-ws_ext_discount_amt)+ws_ext_sales_price) as double precision) /2) ),
  sum(ws_ext_list_price-ws_ext_discount_amt), max(ws_net_paid));
-- Added from the SF100 profiles of the queries Firebolt lost to Vertica by more than 1.5 s (same SQL; each index was
-- measured alone: time before/after, same answer). q88: counts per sales time, household and store (7.9 -> 0.2 s);
-- q28: list-price bands per quantity (4.9 -> 0.3 s); q99: shipping-delay buckets per ship date, warehouse, ship mode
-- and call center (2.2 -> 0.2 s). Tried and NOT kept: q09 (per-quantity totals: not used, the optimizer merges the
-- subqueries first), q59 (per store and day: not used, the CASE is on a date_dim column), q47 (per item, store and day:
-- used, but 5.1 -> 11.2 s and 2.6 GB). No index fits q16, q38, q50, q72, q85 (joins of two large tables, join order).
CREATE AGGREGATING INDEX IF NOT EXISTS ss_agg_time_hd_store ON store_sales (ss_sold_time_sk, ss_hdemo_sk, ss_store_sk, count(*));
CREATE AGGREGATING INDEX IF NOT EXISTS ss_agg_qty_price ON store_sales (ss_quantity, ss_list_price, ss_coupon_amt, ss_wholesale_cost,
  count(ss_list_price), avg(cast(ss_list_price as double precision)));
CREATE AGGREGATING INDEX IF NOT EXISTS cs_agg_ship_delay ON catalog_sales (cs_ship_date_sk, cs_warehouse_sk, cs_ship_mode_sk, cs_call_center_sk,
  sum(case when (cs_ship_date_sk - cs_sold_date_sk <= 30 ) then 1 else 0 end),
  sum(case when (cs_ship_date_sk - cs_sold_date_sk > 30) and (cs_ship_date_sk - cs_sold_date_sk <= 60) then 1 else 0 end ),
  sum(case when (cs_ship_date_sk - cs_sold_date_sk > 60) and (cs_ship_date_sk - cs_sold_date_sk <= 90) then 1 else 0 end),
  sum(case when (cs_ship_date_sk - cs_sold_date_sk > 90) and (cs_ship_date_sk - cs_sold_date_sk <= 120) then 1 else 0 end),
  sum(case when (cs_ship_date_sk - cs_sold_date_sk > 120) then 1 else 0 end));
