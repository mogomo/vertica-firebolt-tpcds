-- Firebolt only: written in the generic SQL of the other rewrites; the Firebolt syntax changes of scripts/firebolt/rewrite.py applied.
-- query 38, Firebolt rewritten query (a query Firebolt loses; Vertica rewrote the queries it lost, see sql/vertica/tuned/queries/): the same answer as the
-- generated query. "Customer names and dates found in all three channels" is computed in one pass: the distinct
-- (last name, first name, date) of each channel, tagged with the channel, are put together with UNION ALL and grouped;
-- a group with 3 rows was found in all three channels (each channel contributes at most one row, and GROUP BY puts
-- NULLs together as INTERSECT does) - instead of two INTERSECTs of the three sets.
-- generated text: same at every scale factor (checked: SF1, SF10, SF100), so this file serves all of them
select count(*) from (
    select c_last_name, c_first_name, d_date
    from (
        select distinct c_last_name, c_first_name, d_date, 1 as channel
        from store_sales, date_dim, customer
        where store_sales.ss_sold_date_sk = date_dim.d_date_sk
          and store_sales.ss_customer_sk = customer.c_customer_sk
          and d_month_seq between 1212 and 1212 + 11
        union all
        select distinct c_last_name, c_first_name, d_date, 2 as channel
        from catalog_sales, date_dim, customer
        where catalog_sales.cs_sold_date_sk = date_dim.d_date_sk
          and catalog_sales.cs_bill_customer_sk = customer.c_customer_sk
          and d_month_seq between 1212 and 1212 + 11
        union all
        select distinct c_last_name, c_first_name, d_date, 3 as channel
        from web_sales, date_dim, customer
        where web_sales.ws_sold_date_sk = date_dim.d_date_sk
          and web_sales.ws_bill_customer_sk = customer.c_customer_sk
          and d_month_seq between 1212 and 1212 + 11
    ) per_channel
    group by c_last_name, c_first_name, d_date
    having count(*) = 3
) hot_cust
limit 100;
