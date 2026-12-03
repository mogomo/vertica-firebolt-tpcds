-- Firebolt port of sql/vertica/tuned/queries/query95.sql (shared rewritten set: the same logic runs on both products). Vertica's
-- projection hints (PROJS) removed; the Firebolt syntax changes of scripts/firebolt/rewrite.py applied. Header of the original:
-- query 95, Vertica tuned per query: the same answer as the generated query. "Orders shipped from two different
-- generated text: same at every scale factor (checked: SF1, SF10, SF100), so this file serves all of them
-- warehouses" is computed per order (min(warehouse) <> max(warehouse); NULL warehouses are ignored, as by "<>" in the
-- generated self-join) instead of joining web_sales with itself on the order number; the second subquery
-- ("returned orders that are in ws_wh") reduces to "returned orders", since the order is already required to be in ws_wh.
with ws_wh as
(select ws_order_number
 from web_sales
 group by ws_order_number
 having min(ws_warehouse_sk) <> max(ws_warehouse_sk))
select count(distinct ws_order_number) as "order count"
      ,sum(ws_ext_ship_cost) as "total shipping cost"
      ,sum(ws_net_profit) as "total net profit"
from web_sales ws1, date_dim, customer_address, web_site
where d_date between '1999-5-01' and (cast('1999-5-01' as date) + 60)
  and ws1.ws_ship_date_sk = d_date_sk
  and ws1.ws_ship_addr_sk = ca_address_sk
  and ca_state = 'TX'
  and ws1.ws_web_site_sk = web_site_sk
  and web_company_name = 'pri'
  and ws1.ws_order_number in (select ws_order_number from ws_wh)
  and ws1.ws_order_number in (select wr_order_number from web_returns)
order by count(distinct ws_order_number)
limit 100;
