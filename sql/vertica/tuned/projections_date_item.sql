-- Vertica tuned track: projections added after the qprof analysis (@SCHEMA@ = target schema; _drop.sql removes them).
-- 1. Date-leading copies of store_sales and catalog_sales with all columns: the designed projections that cover most
--    queries lead with ss_store_sk / cs_call_center_sk, so a date-range query (query 5: 15 days) read all rows.
-- 2. Narrow copies of the three sales tables sorted by (item, customer) for query 78 (grouped by item and customer
--    for one year): GROUPBY PIPELINED instead of a spilling GROUPBY HASH, merge joins between the channels.
CREATE PROJECTION IF NOT EXISTS @SCHEMA@.store_sales_t_date AS SELECT * FROM @SCHEMA@.store_sales
  ORDER BY ss_sold_date_sk, ss_item_sk UNSEGMENTED ALL NODES;
CREATE PROJECTION IF NOT EXISTS @SCHEMA@.catalog_sales_t_date AS SELECT * FROM @SCHEMA@.catalog_sales
  ORDER BY cs_sold_date_sk, cs_item_sk UNSEGMENTED ALL NODES;
CREATE PROJECTION IF NOT EXISTS @SCHEMA@.store_sales_t_ic AS
  SELECT ss_item_sk, ss_customer_sk, ss_sold_date_sk, ss_ticket_number, ss_quantity, ss_wholesale_cost, ss_sales_price
  FROM @SCHEMA@.store_sales ORDER BY ss_item_sk, ss_customer_sk, ss_sold_date_sk UNSEGMENTED ALL NODES;
CREATE PROJECTION IF NOT EXISTS @SCHEMA@.catalog_sales_t_ic AS
  SELECT cs_item_sk, cs_bill_customer_sk, cs_sold_date_sk, cs_order_number, cs_quantity, cs_wholesale_cost, cs_sales_price
  FROM @SCHEMA@.catalog_sales ORDER BY cs_item_sk, cs_bill_customer_sk, cs_sold_date_sk UNSEGMENTED ALL NODES;
CREATE PROJECTION IF NOT EXISTS @SCHEMA@.web_sales_t_ic AS
  SELECT ws_item_sk, ws_bill_customer_sk, ws_sold_date_sk, ws_order_number, ws_quantity, ws_wholesale_cost, ws_sales_price
  FROM @SCHEMA@.web_sales ORDER BY ws_item_sk, ws_bill_customer_sk, ws_sold_date_sk UNSEGMENTED ALL NODES;
SELECT REFRESH('@SCHEMA@.store_sales, @SCHEMA@.catalog_sales, @SCHEMA@.web_sales');
SELECT ANALYZE_STATISTICS('@SCHEMA@.store_sales', 100);
SELECT ANALYZE_STATISTICS('@SCHEMA@.catalog_sales', 100);
SELECT ANALYZE_STATISTICS('@SCHEMA@.web_sales', 100);
