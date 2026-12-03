-- Firebolt port of sql/vertica/tuned/queries/query04.sql (shared rewritten set: the same logic runs on both products). Vertica's
-- projection hints (PROJS) removed; the Firebolt syntax changes of scripts/firebolt/rewrite.py applied. Header of the original:
-- query 4, Vertica tuned per query: the same answer as the generated query. The customer-year totals are summed per
-- generated text: same at every scale factor (checked: SF1, SF10, SF100), so this file serves all of them
-- customer surrogate key (c_customer_sk <-> c_customer_id is one-to-one) with the same aggregate expression, so the
-- live aggregate projections ss/cs/ws_lap_q04 serve them; the years of each channel are put side by side, the same
-- conditions are applied, and customer is joined only for the rows that qualify (instead of grouping ~25M rows by
-- seven customer text columns and joining the six year totals on customer_id).
with st as (select ss_customer_sk sk, d_year dyear,
                   sum(cast(((ss_ext_list_price-ss_ext_wholesale_cost-ss_ext_discount_amt)+ss_ext_sales_price) as double precision) /2) year_total
            from store_sales, date_dim where ss_sold_date_sk = d_date_sk and d_year in (2001, 2001+1)
            group by ss_customer_sk, d_year),
     ct as (select cs_bill_customer_sk sk, d_year dyear,
                   sum((cast(((cs_ext_list_price-cs_ext_wholesale_cost-cs_ext_discount_amt)+cs_ext_sales_price) as double precision) /2) ) year_total
            from catalog_sales, date_dim where cs_sold_date_sk = d_date_sk and d_year in (2001, 2001+1)
            group by cs_bill_customer_sk, d_year),
     wt as (select ws_bill_customer_sk sk, d_year dyear,
                   sum((cast(((ws_ext_list_price-ws_ext_wholesale_cost-ws_ext_discount_amt)+ws_ext_sales_price) as double precision) /2) ) year_total
            from web_sales, date_dim where ws_sold_date_sk = d_date_sk and d_year in (2001, 2001+1)
            group by ws_bill_customer_sk, d_year),
     s as (select sk, sum(case when dyear = 2001 then year_total end) y1, sum(case when dyear = 2001+1 then year_total end) y2
           from st group by sk),
     c as (select sk, sum(case when dyear = 2001 then year_total end) y1, sum(case when dyear = 2001+1 then year_total end) y2
           from ct group by sk),
     w as (select sk, sum(case when dyear = 2001 then year_total end) y1, sum(case when dyear = 2001+1 then year_total end) y2
           from wt group by sk)
select customer.c_customer_id, customer.c_first_name, customer.c_last_name, customer.c_email_address
from s join c on c.sk = s.sk join w on w.sk = s.sk join customer on customer.c_customer_sk = s.sk
where s.y1 > 0 and c.y1 > 0 and w.y1 > 0 and s.y2 is not null and c.y2 is not null and w.y2 is not null
  and case when c.y1 > 0 then cast(c.y2 as double precision) / c.y1 else null end > case when s.y1 > 0 then cast(s.y2 as double precision) / s.y1 else null end
  and case when c.y1 > 0 then cast(c.y2 as double precision) / c.y1 else null end > case when w.y1 > 0 then cast(w.y2 as double precision) / w.y1 else null end
order by customer.c_customer_id, customer.c_first_name, customer.c_last_name, customer.c_email_address
limit 100;
