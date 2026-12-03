-- Vertica tuned track: live aggregate projections for the customer-year totals of queries 4, 11 and 74.
-- Each sums exactly the expression the query sums (Vertica matches the aggregate expression, it does not
-- rewrite sum(a - b) as sum(a) - sum(b)), per customer and sales day: the query then groups ~12x fewer rows.
-- @SCHEMA@ = target schema. lap_customer_year_drop.sql removes them.
CREATE PROJECTION IF NOT EXISTS @SCHEMA@.ss_lap_q04 AS SELECT ss_customer_sk, ss_sold_date_sk,
  SUM(((ss_ext_list_price-ss_ext_wholesale_cost-ss_ext_discount_amt)+ss_ext_sales_price)/2) AS year_total
  FROM @SCHEMA@.store_sales GROUP BY ss_customer_sk, ss_sold_date_sk;
CREATE PROJECTION IF NOT EXISTS @SCHEMA@.cs_lap_q04 AS SELECT cs_bill_customer_sk, cs_sold_date_sk,
  SUM((((cs_ext_list_price-cs_ext_wholesale_cost-cs_ext_discount_amt)+cs_ext_sales_price)/2)) AS year_total
  FROM @SCHEMA@.catalog_sales GROUP BY cs_bill_customer_sk, cs_sold_date_sk;
CREATE PROJECTION IF NOT EXISTS @SCHEMA@.ws_lap_q04 AS SELECT ws_bill_customer_sk, ws_sold_date_sk,
  SUM((((ws_ext_list_price-ws_ext_wholesale_cost-ws_ext_discount_amt)+ws_ext_sales_price)/2)) AS year_total
  FROM @SCHEMA@.web_sales GROUP BY ws_bill_customer_sk, ws_sold_date_sk;
CREATE PROJECTION IF NOT EXISTS @SCHEMA@.ss_lap_q11 AS SELECT ss_customer_sk, ss_sold_date_sk,
  SUM(ss_ext_list_price-ss_ext_discount_amt) AS year_total
  FROM @SCHEMA@.store_sales GROUP BY ss_customer_sk, ss_sold_date_sk;
CREATE PROJECTION IF NOT EXISTS @SCHEMA@.ws_lap_q11 AS SELECT ws_bill_customer_sk, ws_sold_date_sk,
  SUM(ws_ext_list_price-ws_ext_discount_amt) AS year_total
  FROM @SCHEMA@.web_sales GROUP BY ws_bill_customer_sk, ws_sold_date_sk;
CREATE PROJECTION IF NOT EXISTS @SCHEMA@.ss_lap_q74 AS SELECT ss_customer_sk, ss_sold_date_sk, MAX(ss_net_paid) AS year_total
  FROM @SCHEMA@.store_sales GROUP BY ss_customer_sk, ss_sold_date_sk;
CREATE PROJECTION IF NOT EXISTS @SCHEMA@.ws_lap_q74 AS SELECT ws_bill_customer_sk, ws_sold_date_sk, MAX(ws_net_paid) AS year_total
  FROM @SCHEMA@.web_sales GROUP BY ws_bill_customer_sk, ws_sold_date_sk;
SELECT REFRESH('@SCHEMA@.store_sales, @SCHEMA@.catalog_sales, @SCHEMA@.web_sales');
