-- Firebolt port of sql/vertica/tuned/queries/query74.sql (shared rewritten set: the same logic runs on both products). Vertica's
-- projection hints (PROJS) removed; the Firebolt syntax changes of scripts/firebolt/rewrite.py applied. Header of the original:
-- query 74, Vertica tuned per query: the same answer as the generated query, computed as query 11: the yearly
-- maximum per customer surrogate key (live aggregate projections ss/ws_lap_q74 keep the maximum per customer and
-- day), the two years side by side, customer joined last.
-- generated text: same at every scale factor (checked: SF1, SF10, SF100), so this file serves all of them
with st as (select ss_customer_sk sk, d_year dyear, max(ss_net_paid) year_total
            from store_sales, date_dim where ss_sold_date_sk = d_date_sk and d_year in (2001, 2001+1)
            group by ss_customer_sk, d_year),
     wt as (select ws_bill_customer_sk sk, d_year dyear, max(ws_net_paid) year_total
            from web_sales, date_dim where ws_sold_date_sk = d_date_sk and d_year in (2001, 2001+1)
            group by ws_bill_customer_sk, d_year),
     s as (select sk, max(case when dyear = 2001 then year_total end) y1, max(case when dyear = 2001+1 then year_total end) y2
           from st group by sk),
     w as (select sk, max(case when dyear = 2001 then year_total end) y1, max(case when dyear = 2001+1 then year_total end) y2
           from wt group by sk)
select customer.c_customer_id, customer.c_first_name, customer.c_last_name
from s join w on w.sk = s.sk join customer on customer.c_customer_sk = s.sk
where s.y1 > 0 and w.y1 > 0 and s.y2 is not null and w.y2 is not null
  and case when w.y1 > 0 then cast(w.y2 as double precision) / w.y1 else null end > case when s.y1 > 0 then cast(s.y2 as double precision) / s.y1 else null end
order by 2, 1, 3
limit 100;
