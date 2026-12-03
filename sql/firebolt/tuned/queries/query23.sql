-- Firebolt port of sql/vertica/tuned/queries/query23.sql (shared rewritten set: the same logic runs on both products). Vertica's
-- projection hints (PROJS) removed; the Firebolt syntax changes of scripts/firebolt/rewrite.py applied. Header of the original:
-- query 23 (two statements), Vertica tuned per query: the same answers as the generated query.
-- generated text: same at every scale factor (checked: SF1, SF10, SF100), so this file serves all of them
-- frequent_ss_items: grouped by (ss_item_sk, ss_sold_date_sk) - the item key determines its description, a date key is
-- exactly one date - with item kept as an existence filter. max_store_sales / best_ss_customer: grouped by
-- ss_customer_sk, with customer kept as an existence filter (c_customer_sk is its key), served by the live aggregate
-- projection ss_lap_q23 (sum(ss_quantity*ss_sales_price) per customer and day) instead of grouping all store_sales rows
-- after a join to customer. The final selects are unchanged.
with frequent_ss_items as
 (select ss_item_sk item_sk
  from store_sales, date_dim
  where ss_sold_date_sk = d_date_sk
    and d_year in (1999,1999+1,1999+2,1999+3)
    and ss_item_sk in (select i_item_sk from item)
  group by ss_item_sk, ss_sold_date_sk
  having count(*) >4),
 max_store_sales as
 (select max(csales) tpcds_cmax
  from (select ss_customer_sk, sum(ss_quantity*ss_sales_price) csales
        from store_sales, date_dim
        where ss_sold_date_sk = d_date_sk
          and d_year in (1999,1999+1,1999+2,1999+3)
          and ss_customer_sk in (select c_customer_sk from customer)
        group by ss_customer_sk) dt1),
 best_ss_customer as
 (select ss_customer_sk c_customer_sk, sum(ss_quantity*ss_sales_price) ssales
  from store_sales
  where ss_customer_sk in (select c_customer_sk from customer)
  group by ss_customer_sk
  having sum(ss_quantity*ss_sales_price) > (cast(95 as double precision) /100.0) * (select * from max_store_sales))
  select  sum(sales)
 from (select cs_quantity*cs_list_price sales
       from catalog_sales
           ,date_dim 
       where d_year = 1999 
         and d_moy = 1 
         and cs_sold_date_sk = d_date_sk 
         and cs_item_sk in (select item_sk from frequent_ss_items)
         and cs_bill_customer_sk in (select c_customer_sk from best_ss_customer)
      union all
      select ws_quantity*ws_list_price sales
       from web_sales 
           ,date_dim 
       where d_year = 1999 
         and d_moy = 1 
         and ws_sold_date_sk = d_date_sk 
         and ws_item_sk in (select item_sk from frequent_ss_items)
         and ws_bill_customer_sk in (select c_customer_sk from best_ss_customer)) dt2 
 limit 100;
with frequent_ss_items as
 (select ss_item_sk item_sk
  from store_sales, date_dim
  where ss_sold_date_sk = d_date_sk
    and d_year in (1999,1999+1,1999+2,1999+3)
    and ss_item_sk in (select i_item_sk from item)
  group by ss_item_sk, ss_sold_date_sk
  having count(*) >4),
 max_store_sales as
 (select max(csales) tpcds_cmax
  from (select ss_customer_sk, sum(ss_quantity*ss_sales_price) csales
        from store_sales, date_dim
        where ss_sold_date_sk = d_date_sk
          and d_year in (1999,1999+1,1999+2,1999+3)
          and ss_customer_sk in (select c_customer_sk from customer)
        group by ss_customer_sk) dt1),
 best_ss_customer as
 (select ss_customer_sk c_customer_sk, sum(ss_quantity*ss_sales_price) ssales
  from store_sales
  where ss_customer_sk in (select c_customer_sk from customer)
  group by ss_customer_sk
  having sum(ss_quantity*ss_sales_price) > (cast(95 as double precision) /100.0) * (select * from max_store_sales))
  select  c_last_name,c_first_name,sales
 from (select c_last_name,c_first_name,sum(cs_quantity*cs_list_price) sales
        from catalog_sales
            ,customer
            ,date_dim 
        where d_year = 1999 
         and d_moy = 1 
         and cs_sold_date_sk = d_date_sk 
         and cs_item_sk in (select item_sk from frequent_ss_items)
         and cs_bill_customer_sk in (select c_customer_sk from best_ss_customer)
         and cs_bill_customer_sk = c_customer_sk 
       group by c_last_name,c_first_name
      union all
      select c_last_name,c_first_name,sum(ws_quantity*ws_list_price) sales
       from web_sales
           ,customer
           ,date_dim 
       where d_year = 1999 
         and d_moy = 1 
         and ws_sold_date_sk = d_date_sk 
         and ws_item_sk in (select item_sk from frequent_ss_items)
         and ws_bill_customer_sk in (select c_customer_sk from best_ss_customer)
         and ws_bill_customer_sk = c_customer_sk
       group by c_last_name,c_first_name) dt4 
     order by c_last_name,c_first_name,sales
  limit 100;
