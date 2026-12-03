-- Firebolt port of sql/vertica/tuned/queries/query14.sql (shared rewritten set: the same logic runs on both products). Vertica's
-- projection hints (PROJS) removed; the Firebolt syntax changes of scripts/firebolt/rewrite.py applied. Header of the original:
-- query 14 (two statements), Vertica tuned per query: the same answers as the generated query.
-- generated text: same at every scale factor (checked: SF1, SF10, SF100), so this file serves all of them
-- cross_items: the distinct item keys sold per channel in the three years are found first (date keys restricted exactly by
-- IN, and by their min..max range so the date-sorted projections *_t_date are read for these years only - hint PROJS),
-- then mapped to (brand, class, category) and intersected: the same set as joining every sales row to item first.
-- avg_sales: AVG over the union = sum of the products / count of the non-NULL products, summed per channel (the live
-- aggregate projections ss/cs/ws_lap_q14 keep both per day). The final selects are unchanged.
with cross_items as
 (select i_item_sk ss_item_sk
  from item,
  (select i_brand_id brand_id, i_class_id class_id, i_category_id category_id
   from item where i_item_sk in (select ss_item_sk from store_sales 
       where ss_sold_date_sk in (select d_date_sk from date_dim where d_year between 1998 AND 1998 + 2)
         and ss_sold_date_sk between (select min(d_date_sk) from date_dim where d_year between 1998 AND 1998 + 2)
                      and (select max(d_date_sk) from date_dim where d_year between 1998 AND 1998 + 2))
   intersect
   select i_brand_id, i_class_id, i_category_id
   from item where i_item_sk in (select cs_item_sk from catalog_sales 
       where cs_sold_date_sk in (select d_date_sk from date_dim where d_year between 1998 AND 1998 + 2)
         and cs_sold_date_sk between (select min(d_date_sk) from date_dim where d_year between 1998 AND 1998 + 2)
                      and (select max(d_date_sk) from date_dim where d_year between 1998 AND 1998 + 2))
   intersect
   select i_brand_id, i_class_id, i_category_id
   from item where i_item_sk in (select ws_item_sk from web_sales
       where ws_sold_date_sk in (select d_date_sk from date_dim where d_year between 1998 AND 1998 + 2)
         and ws_sold_date_sk between (select min(d_date_sk) from date_dim where d_year between 1998 AND 1998 + 2)
                      and (select max(d_date_sk) from date_dim where d_year between 1998 AND 1998 + 2))) dt1
  where i_brand_id = brand_id
    and i_class_id = class_id
    and i_category_id = category_id),
 avg_sales as
 (select cast(sum(s) as double precision) / sum(n) average_sales
  from (select sum(ss_quantity*ss_list_price) s, count(ss_quantity*ss_list_price) n
        from store_sales, date_dim where ss_sold_date_sk = d_date_sk and d_year between 1998 and 1998 + 2
        union all
        select sum(cs_quantity*cs_list_price), count(cs_quantity*cs_list_price)
        from catalog_sales, date_dim where cs_sold_date_sk = d_date_sk and d_year between 1998 and 1998 + 2
        union all
        select sum(ws_quantity*ws_list_price), count(ws_quantity*ws_list_price)
        from web_sales, date_dim where ws_sold_date_sk = d_date_sk and d_year between 1998 and 1998 + 2) x)
  select  channel, i_brand_id,i_class_id,i_category_id,sum(sales), sum(number_sales)
 from(
       select 'store' channel, i_brand_id,i_class_id
             ,i_category_id,sum(ss_quantity*ss_list_price) sales
             , count(*) number_sales
       from store_sales
           ,item
           ,date_dim
       where ss_item_sk in (select ss_item_sk from cross_items)
         and ss_item_sk = i_item_sk
         and ss_sold_date_sk = d_date_sk
         and d_year = 1998+2 
         and d_moy = 11
       group by i_brand_id,i_class_id,i_category_id
       having sum(ss_quantity*ss_list_price) > (select average_sales from avg_sales)
       union all
       select 'catalog' channel, i_brand_id,i_class_id,i_category_id, sum(cs_quantity*cs_list_price) sales, count(*) number_sales
       from catalog_sales
           ,item
           ,date_dim
       where cs_item_sk in (select ss_item_sk from cross_items)
         and cs_item_sk = i_item_sk
         and cs_sold_date_sk = d_date_sk
         and d_year = 1998+2 
         and d_moy = 11
       group by i_brand_id,i_class_id,i_category_id
       having sum(cs_quantity*cs_list_price) > (select average_sales from avg_sales)
       union all
       select 'web' channel, i_brand_id,i_class_id,i_category_id, sum(ws_quantity*ws_list_price) sales , count(*) number_sales
       from web_sales
           ,item
           ,date_dim
       where ws_item_sk in (select ss_item_sk from cross_items)
         and ws_item_sk = i_item_sk
         and ws_sold_date_sk = d_date_sk
         and d_year = 1998+2
         and d_moy = 11
       group by i_brand_id,i_class_id,i_category_id
       having sum(ws_quantity*ws_list_price) > (select average_sales from avg_sales)
 ) y
 group by rollup (channel, i_brand_id,i_class_id,i_category_id)
 order by channel,i_brand_id,i_class_id,i_category_id
 limit 100;
with cross_items as
 (select i_item_sk ss_item_sk
  from item,
  (select i_brand_id brand_id, i_class_id class_id, i_category_id category_id
   from item where i_item_sk in (select ss_item_sk from store_sales 
       where ss_sold_date_sk in (select d_date_sk from date_dim where d_year between 1998 AND 1998 + 2)
         and ss_sold_date_sk between (select min(d_date_sk) from date_dim where d_year between 1998 AND 1998 + 2)
                      and (select max(d_date_sk) from date_dim where d_year between 1998 AND 1998 + 2))
   intersect
   select i_brand_id, i_class_id, i_category_id
   from item where i_item_sk in (select cs_item_sk from catalog_sales 
       where cs_sold_date_sk in (select d_date_sk from date_dim where d_year between 1998 AND 1998 + 2)
         and cs_sold_date_sk between (select min(d_date_sk) from date_dim where d_year between 1998 AND 1998 + 2)
                      and (select max(d_date_sk) from date_dim where d_year between 1998 AND 1998 + 2))
   intersect
   select i_brand_id, i_class_id, i_category_id
   from item where i_item_sk in (select ws_item_sk from web_sales
       where ws_sold_date_sk in (select d_date_sk from date_dim where d_year between 1998 AND 1998 + 2)
         and ws_sold_date_sk between (select min(d_date_sk) from date_dim where d_year between 1998 AND 1998 + 2)
                      and (select max(d_date_sk) from date_dim where d_year between 1998 AND 1998 + 2))) dt1
  where i_brand_id = brand_id
    and i_class_id = class_id
    and i_category_id = category_id),
 avg_sales as
 (select cast(sum(s) as double precision) / sum(n) average_sales
  from (select sum(ss_quantity*ss_list_price) s, count(ss_quantity*ss_list_price) n
        from store_sales, date_dim where ss_sold_date_sk = d_date_sk and d_year between 1998 and 1998 + 2
        union all
        select sum(cs_quantity*cs_list_price), count(cs_quantity*cs_list_price)
        from catalog_sales, date_dim where cs_sold_date_sk = d_date_sk and d_year between 1998 and 1998 + 2
        union all
        select sum(ws_quantity*ws_list_price), count(ws_quantity*ws_list_price)
        from web_sales, date_dim where ws_sold_date_sk = d_date_sk and d_year between 1998 and 1998 + 2) x)
  select  this_year.channel ty_channel
                           ,this_year.i_brand_id ty_brand
                           ,this_year.i_class_id ty_class
                           ,this_year.i_category_id ty_category
                           ,this_year.sales ty_sales
                           ,this_year.number_sales ty_number_sales
                           ,last_year.channel ly_channel
                           ,last_year.i_brand_id ly_brand
                           ,last_year.i_class_id ly_class
                           ,last_year.i_category_id ly_category
                           ,last_year.sales ly_sales
                           ,last_year.number_sales ly_number_sales 
 from
 (select 'store' channel, i_brand_id,i_class_id,i_category_id
        ,sum(ss_quantity*ss_list_price) sales, count(*) number_sales
 from store_sales 
     ,item
     ,date_dim
 where ss_item_sk in (select ss_item_sk from cross_items)
   and ss_item_sk = i_item_sk
   and ss_sold_date_sk = d_date_sk
   and d_week_seq = (select d_week_seq
                     from date_dim
                     where d_year = 1998 + 1
                       and d_moy = 12
                       and d_dom = 16)
 group by i_brand_id,i_class_id,i_category_id
 having sum(ss_quantity*ss_list_price) > (select average_sales from avg_sales)) this_year,
 (select 'store' channel, i_brand_id,i_class_id
        ,i_category_id, sum(ss_quantity*ss_list_price) sales, count(*) number_sales
 from store_sales
     ,item
     ,date_dim
 where ss_item_sk in (select ss_item_sk from cross_items)
   and ss_item_sk = i_item_sk
   and ss_sold_date_sk = d_date_sk
   and d_week_seq = (select d_week_seq
                     from date_dim
                     where d_year = 1998
                       and d_moy = 12
                       and d_dom = 16)
 group by i_brand_id,i_class_id,i_category_id
 having sum(ss_quantity*ss_list_price) > (select average_sales from avg_sales)) last_year
 where this_year.i_brand_id= last_year.i_brand_id
   and this_year.i_class_id = last_year.i_class_id
   and this_year.i_category_id = last_year.i_category_id
 order by this_year.channel, this_year.i_brand_id, this_year.i_class_id, this_year.i_category_id
 limit 100;
