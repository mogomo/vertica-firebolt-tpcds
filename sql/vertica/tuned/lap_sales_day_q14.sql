-- Vertica tuned track: live aggregate projections for the average sale of query 14 (@SCHEMA@ = target schema).
-- AVG(x) = SUM(x) / COUNT(x): both kept per sales day, for each channel.
CREATE PROJECTION IF NOT EXISTS @SCHEMA@.ss_lap_q14 AS SELECT ss_sold_date_sk, SUM(ss_quantity*ss_list_price) AS s,
  COUNT(ss_quantity*ss_list_price) AS n FROM @SCHEMA@.store_sales GROUP BY ss_sold_date_sk;
CREATE PROJECTION IF NOT EXISTS @SCHEMA@.cs_lap_q14 AS SELECT cs_sold_date_sk, SUM(cs_quantity*cs_list_price) AS s,
  COUNT(cs_quantity*cs_list_price) AS n FROM @SCHEMA@.catalog_sales GROUP BY cs_sold_date_sk;
CREATE PROJECTION IF NOT EXISTS @SCHEMA@.ws_lap_q14 AS SELECT ws_sold_date_sk, SUM(ws_quantity*ws_list_price) AS s,
  COUNT(ws_quantity*ws_list_price) AS n FROM @SCHEMA@.web_sales GROUP BY ws_sold_date_sk;
SELECT REFRESH('@SCHEMA@.store_sales, @SCHEMA@.catalog_sales, @SCHEMA@.web_sales');
