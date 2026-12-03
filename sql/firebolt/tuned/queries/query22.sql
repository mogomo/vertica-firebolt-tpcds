-- Firebolt port of sql/vertica/tuned/queries/query22.sql (shared rewritten set: the same logic runs on both products). Vertica's
-- projection hints (PROJS) removed; the Firebolt syntax changes of scripts/firebolt/rewrite.py applied. Header of the original:
-- query 22, Vertica tuned per query: the same answer as the generated query. The 12 months of inventory are first
-- summed and counted per item (inv_item_sk), then joined to item and rolled up; the average is sum / count, as
-- AVG is defined (NULL quantities are ignored by both; a group without values gives NULL).
-- generated text: same at every scale factor (checked: SF1, SF10, SF100), so this file serves all of them
with per_item as (
  select inv_item_sk, sum(inv_quantity_on_hand) qsum, count(inv_quantity_on_hand) qcnt
  from inventory, date_dim
  where inv_date_sk = d_date_sk and d_month_seq between 1212 and 1212 + 11
  group by inv_item_sk)
select i_product_name, i_brand, i_class, i_category,
       cast(sum(qsum) as double precision) / nullif(sum(qcnt), 0) qoh
from per_item, item
where inv_item_sk = i_item_sk
group by rollup(i_product_name, i_brand, i_class, i_category)
order by qoh, i_product_name, i_brand, i_class, i_category
limit 100;
