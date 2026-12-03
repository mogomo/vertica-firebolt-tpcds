-- Firebolt only: written in the generic SQL of the other rewrites; the Firebolt syntax changes of scripts/firebolt/rewrite.py applied.
-- query 85, Firebolt rewritten query (a query Firebolt loses; Vertica rewrote the queries it lost, see sql/vertica/tuned/queries/): the same answer as the
-- generated query. Each web return is first joined with its two demographics rows (refunded and returning), keeping
-- only returns whose two rows have the same marital and education status and one of the three wanted combinations;
-- then the sales, page, address, date and reason are joined and the price / profit bands applied per combination
-- (the generated text lets the optimizer join customer_demographics with itself, about 27 billion rows at SF100).
-- generated text: same at every scale factor (checked: SF1, SF10, SF100), so this file serves all of them
with wr_cd as
(select wr_item_sk, wr_order_number, wr_refunded_cash, wr_fee, wr_refunded_addr_sk, wr_reason_sk,
        cd1.cd_marital_status as ms, cd1.cd_education_status as es
 from web_returns, customer_demographics cd1, customer_demographics cd2
 where cd1.cd_demo_sk = wr_refunded_cdemo_sk
   and cd2.cd_demo_sk = wr_returning_cdemo_sk
   and cd1.cd_marital_status = cd2.cd_marital_status
   and cd1.cd_education_status = cd2.cd_education_status
   and ((cd1.cd_marital_status = 'M' and cd1.cd_education_status = '4 yr Degree')
     or (cd1.cd_marital_status = 'D' and cd1.cd_education_status = 'Primary')
     or (cd1.cd_marital_status = 'U' and cd1.cd_education_status = 'Advanced Degree')))
select  substr(r_reason_desc,1,20)
       ,avg(cast(ws_quantity as double precision))
       ,avg(cast(wr_refunded_cash as double precision))
       ,avg(cast(wr_fee as double precision))
 from web_sales, wr_cd, web_page, customer_address, date_dim, reason
 where ws_web_page_sk = wp_web_page_sk
   and ws_item_sk = wr_item_sk
   and ws_order_number = wr_order_number
   and ws_sold_date_sk = d_date_sk and d_year = 1998
   and ca_address_sk = wr_refunded_addr_sk
   and r_reason_sk = wr_reason_sk
   and ((ms = 'M' and es = '4 yr Degree' and ws_sales_price between 100.00 and 150.00)
     or (ms = 'D' and es = 'Primary' and ws_sales_price between 50.00 and 100.00)
     or (ms = 'U' and es = 'Advanced Degree' and ws_sales_price between 150.00 and 200.00))
   and
   (
    (
     ca_country = 'United States'
     and
     ca_state in ('KY', 'GA', 'NM')
     and ws_net_profit between 100 and 200
    )
    or
    (
     ca_country = 'United States'
     and
     ca_state in ('MT', 'OR', 'IN')
     and ws_net_profit between 150 and 300
    )
    or
    (
     ca_country = 'United States'
     and
     ca_state in ('WI', 'MO', 'WV')
     and ws_net_profit between 50 and 250
    )
   )
group by r_reason_desc
order by substr(r_reason_desc,1,20)
        ,avg(cast(ws_quantity as double precision))
        ,avg(cast(wr_refunded_cash as double precision))
        ,avg(cast(wr_fee as double precision))
limit 100;
