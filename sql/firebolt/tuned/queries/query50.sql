-- Firebolt only: written in the generic SQL of the other rewrites; the Firebolt syntax changes of scripts/firebolt/rewrite.py applied.
-- query 50, Firebolt rewritten query (a query Firebolt loses; Vertica rewrote the queries it lost, see sql/vertica/tuned/queries/): the same answer as the
-- generated query. The returns of the month (d_year 2000, d_moy 9) are found first, and store_sales is reduced to the
-- tickets of those returns before the join with the store and the sales date (the generated text lets the optimizer
-- join all store_sales rows with store and date_dim first); the join conditions are unchanged.
-- generated text: same at every scale factor (checked: SF1, SF10, SF100), so this file serves all of them
with sr_month as
(select sr_ticket_number, sr_item_sk, sr_customer_sk, sr_returned_date_sk
 from store_returns, date_dim d2
 where sr_returned_date_sk = d2.d_date_sk
   and d2.d_year = 2000
   and d2.d_moy = 9),
ss_returned as
(select ss_ticket_number, ss_item_sk, ss_customer_sk, ss_sold_date_sk, ss_store_sk
 from store_sales
 where ss_ticket_number in (select sr_ticket_number from sr_month))
select
   s_store_name
  ,s_company_id
  ,s_street_number
  ,s_street_name
  ,s_street_type
  ,s_suite_number
  ,s_city
  ,s_county
  ,s_state
  ,s_zip
  ,sum(case when (sr_returned_date_sk - ss_sold_date_sk <= 30 ) then 1 else 0 end)  as "30 days"
  ,sum(case when (sr_returned_date_sk - ss_sold_date_sk > 30) and
                 (sr_returned_date_sk - ss_sold_date_sk <= 60) then 1 else 0 end )  as "31-60 days"
  ,sum(case when (sr_returned_date_sk - ss_sold_date_sk > 60) and
                 (sr_returned_date_sk - ss_sold_date_sk <= 90) then 1 else 0 end)  as "61-90 days"
  ,sum(case when (sr_returned_date_sk - ss_sold_date_sk > 90) and
                 (sr_returned_date_sk - ss_sold_date_sk <= 120) then 1 else 0 end)  as "91-120 days"
  ,sum(case when (sr_returned_date_sk - ss_sold_date_sk  > 120) then 1 else 0 end)  as ">120 days"
from
   ss_returned
  ,sr_month
  ,store
  ,date_dim d1
where
    ss_ticket_number = sr_ticket_number
and ss_item_sk = sr_item_sk
and ss_sold_date_sk   = d1.d_date_sk
and ss_customer_sk = sr_customer_sk
and ss_store_sk = s_store_sk
group by
   s_store_name
  ,s_company_id
  ,s_street_number
  ,s_street_name
  ,s_street_type
  ,s_suite_number
  ,s_city
  ,s_county
  ,s_state
  ,s_zip
order by s_store_name
        ,s_company_id
        ,s_street_number
        ,s_street_name
        ,s_street_type
        ,s_suite_number
        ,s_city
        ,s_county
        ,s_state
        ,s_zip
limit 100;
