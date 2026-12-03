-- removes the projections of projections_date_item.sql
DROP PROJECTION IF EXISTS @SCHEMA@.store_sales_t_date;
DROP PROJECTION IF EXISTS @SCHEMA@.catalog_sales_t_date;
DROP PROJECTION IF EXISTS @SCHEMA@.store_sales_t_ic;
DROP PROJECTION IF EXISTS @SCHEMA@.catalog_sales_t_ic;
DROP PROJECTION IF EXISTS @SCHEMA@.web_sales_t_ic;
