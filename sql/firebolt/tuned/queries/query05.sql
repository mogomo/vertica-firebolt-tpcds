-- Firebolt port of sql/vertica/tuned/queries/query05.sql (shared rewritten set: the same logic runs on both products). Vertica's
-- projection hints (PROJS) removed; the Firebolt syntax changes of scripts/firebolt/rewrite.py applied. Header of the original:
-- query 5, Vertica tuned per query: the same answer as the generated query. In the web channel, the returns are
-- generated text: same at every scale factor (checked: SF1, SF10, SF100), so this file serves all of them
-- restricted to the 15-day window before they are outer-joined to web_sales (the generated text joins all web
-- returns of all years to all of web_sales and filters on the return date afterwards). The store and catalog sales
-- are read from the date-sorted projections *_t_date (hint PROJS): the optimizer kept the projections that lead with
-- the store / call center key and read all rows for a 15-day window. Each UNION ALL branch is also restricted to the
-- date keys of the window (d_date_sk is ascending with d_date), so the date-sorted projections are read for 15 days only;
-- the join to date_dim below still applies the exact window.
with ssr as
 (select s_store_id,
        sum(sales_price) as sales,
        sum(profit) as profit,
        sum(return_amt) as returns,
        sum(net_loss) as profit_loss
 from
  ( select  ss_store_sk as store_sk,
            ss_sold_date_sk  as date_sk,
            ss_ext_sales_price as sales_price,
            ss_net_profit as profit,
            cast(0 as decimal(18,2)) as return_amt,
            cast(0 as decimal(18,2)) as net_loss
    from store_sales 
    where ss_sold_date_sk between (select min(d_date_sk) from date_dim where d_date between cast('1998-08-04' as date) and (cast('1998-08-04' as date) + 14))
                and (select max(d_date_sk) from date_dim where d_date between cast('1998-08-04' as date) and (cast('1998-08-04' as date) + 14))
    union all
    select sr_store_sk as store_sk,
           sr_returned_date_sk as date_sk,
           cast(0 as decimal(18,2)) as sales_price,
           cast(0 as decimal(18,2)) as profit,
           sr_return_amt as return_amt,
           sr_net_loss as net_loss
    from store_returns
    where sr_returned_date_sk between (select min(d_date_sk) from date_dim where d_date between cast('1998-08-04' as date) and (cast('1998-08-04' as date) + 14))
                and (select max(d_date_sk) from date_dim where d_date between cast('1998-08-04' as date) and (cast('1998-08-04' as date) + 14))
   ) salesreturns,
     date_dim,
     store
 where date_sk = d_date_sk
       and d_date between cast('1998-08-04' as date) 
                  and (cast('1998-08-04' as date) + 14)
       and store_sk = s_store_sk
 group by s_store_id)
 ,
 csr as
 (select cp_catalog_page_id,
        sum(sales_price) as sales,
        sum(profit) as profit,
        sum(return_amt) as returns,
        sum(net_loss) as profit_loss
 from
  ( select  cs_catalog_page_sk as page_sk,
            cs_sold_date_sk  as date_sk,
            cs_ext_sales_price as sales_price,
            cs_net_profit as profit,
            cast(0 as decimal(18,2)) as return_amt,
            cast(0 as decimal(18,2)) as net_loss
    from catalog_sales 
    where cs_sold_date_sk between (select min(d_date_sk) from date_dim where d_date between cast('1998-08-04' as date) and (cast('1998-08-04' as date) + 14))
                and (select max(d_date_sk) from date_dim where d_date between cast('1998-08-04' as date) and (cast('1998-08-04' as date) + 14))
    union all
    select cr_catalog_page_sk as page_sk,
           cr_returned_date_sk as date_sk,
           cast(0 as decimal(18,2)) as sales_price,
           cast(0 as decimal(18,2)) as profit,
           cr_return_amount as return_amt,
           cr_net_loss as net_loss
    from catalog_returns
    where cr_returned_date_sk between (select min(d_date_sk) from date_dim where d_date between cast('1998-08-04' as date) and (cast('1998-08-04' as date) + 14))
                and (select max(d_date_sk) from date_dim where d_date between cast('1998-08-04' as date) and (cast('1998-08-04' as date) + 14))
   ) salesreturns,
     date_dim,
     catalog_page
 where date_sk = d_date_sk
       and d_date between cast('1998-08-04' as date)
                  and (cast('1998-08-04' as date) + 14)
       and page_sk = cp_catalog_page_sk
 group by cp_catalog_page_id)
 ,
 wsr as
 (select web_site_id,
        sum(sales_price) as sales,
        sum(profit) as profit,
        sum(return_amt) as returns,
        sum(net_loss) as profit_loss
 from
  ( select  ws_web_site_sk as wsr_web_site_sk,
            ws_sold_date_sk  as date_sk,
            ws_ext_sales_price as sales_price,
            ws_net_profit as profit,
            cast(0 as decimal(18,2)) as return_amt,
            cast(0 as decimal(18,2)) as net_loss
    from web_sales
    where ws_sold_date_sk between (select min(d_date_sk) from date_dim where d_date between cast('1998-08-04' as date) and (cast('1998-08-04' as date) + 14))
                and (select max(d_date_sk) from date_dim where d_date between cast('1998-08-04' as date) and (cast('1998-08-04' as date) + 14))
    union all
    select ws_web_site_sk as wsr_web_site_sk,
           wr_returned_date_sk as date_sk,
           cast(0 as decimal(18,2)) as sales_price,
           cast(0 as decimal(18,2)) as profit,
           wr_return_amt as return_amt,
           wr_net_loss as net_loss
    from (select * from web_returns
       where wr_returned_date_sk in (select d_date_sk from date_dim
                                     where d_date between cast('1998-08-04' as date)
                                                      and (cast('1998-08-04' as date) + 14))) web_returns
      left outer join web_sales on
         ( wr_item_sk = ws_item_sk
           and wr_order_number = ws_order_number)
   ) salesreturns,
     date_dim,
     web_site
 where date_sk = d_date_sk
       and d_date between cast('1998-08-04' as date)
                  and (cast('1998-08-04' as date) + 14)
       and wsr_web_site_sk = web_site_sk
 group by web_site_id)
  select  channel
        , id
        , sum(sales) as sales
        , sum(returns) as returns
        , sum(profit) as profit
 from 
 (select 'store channel' as channel
        , 'store' || s_store_id as id
        , sales
        , returns
        , (profit - profit_loss) as profit
 from   ssr
 union all
 select 'catalog channel' as channel
        , 'catalog_page' || cp_catalog_page_id as id
        , sales
        , returns
        , (profit - profit_loss) as profit
 from  csr
 union all
 select 'web channel' as channel
        , 'web_site' || web_site_id as id
        , sales
        , returns
        , (profit - profit_loss) as profit
 from   wsr
 ) x
 group by rollup (channel, id)
 order by channel
         ,id
 limit 100;
