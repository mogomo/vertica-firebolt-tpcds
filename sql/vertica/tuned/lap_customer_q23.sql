-- Vertica tuned track: live aggregate projection for the customer totals of query 23 (@SCHEMA@ = target schema).
CREATE PROJECTION IF NOT EXISTS @SCHEMA@.ss_lap_q23 AS SELECT ss_customer_sk, ss_sold_date_sk,
  SUM(ss_quantity*ss_sales_price) AS csales FROM @SCHEMA@.store_sales GROUP BY ss_customer_sk, ss_sold_date_sk;
SELECT REFRESH('@SCHEMA@.store_sales');
