-- removes the indexes of agg_indexes.sql
DROP AGGREGATING INDEX IF EXISTS ss_agg_cust_day;
DROP AGGREGATING INDEX IF EXISTS cs_agg_cust_day;
DROP AGGREGATING INDEX IF EXISTS ws_agg_cust_day;
DROP AGGREGATING INDEX IF EXISTS ss_agg_time_hd_store;
DROP AGGREGATING INDEX IF EXISTS ss_agg_qty_price;
DROP AGGREGATING INDEX IF EXISTS cs_agg_ship_delay;
