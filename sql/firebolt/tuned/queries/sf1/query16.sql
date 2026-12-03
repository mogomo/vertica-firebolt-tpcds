-- Firebolt only: written in the generic SQL of the other rewrites; the Firebolt syntax changes of scripts/firebolt/rewrite.py applied.
-- query 16 at scale factor 1, Firebolt rewritten query (a query Firebolt loses; Vertica rewrote the queries it lost, see sql/vertica/tuned/queries/): the same
-- answer as the generated query, as query 95. "Another row of the same order shipped from another warehouse" is computed per
-- order (min(warehouse) <> max(warehouse), NULL warehouses ignored as by "<>") instead of a correlated EXISTS over catalog_sales;
-- a row whose own warehouse is NULL never had such a partner ("<>" with NULL is not true), so it is excluded explicitly.
-- The generated text of query 16 differs per scale factor (dates, state, counties), hence one file per scale factor.
-- start query 1 in stream 0 using template query16.tpl
select  
   count(distinct cs_order_number) as "order count"
  ,sum(cs_ext_ship_cost) as "total shipping cost"
  ,sum(cs_net_profit) as "total net profit"
from
   catalog_sales cs1
  ,date_dim
  ,customer_address
  ,call_center
where
    d_date between '1999-2-01' and 
           (cast('1999-2-01' as date) + 60)
and cs1.cs_ship_date_sk = d_date_sk
and cs1.cs_ship_addr_sk = ca_address_sk
and ca_state = 'IL'
and cs1.cs_call_center_sk = cc_call_center_sk
and cc_county in ('Williamson County','Williamson County','Williamson County','Williamson County',
                  'Williamson County'
)
and cs1.cs_warehouse_sk is not null
and cs1.cs_order_number in (select cs_order_number
                            from catalog_sales
                            group by cs_order_number
                            having min(cs_warehouse_sk) <> max(cs_warehouse_sk))
and not exists(select *
               from catalog_returns cr1
               where cs1.cs_order_number = cr1.cr_order_number)
order by count(distinct cs_order_number)
limit 100;

-- end query 1 in stream 0 using template query16.tpl
