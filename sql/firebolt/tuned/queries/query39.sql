-- Firebolt port of sql/vertica/tuned/queries/query39.sql (shared rewritten set: the same logic runs on both products). Vertica's
-- projection hints (PROJS) removed; the Firebolt syntax changes of scripts/firebolt/rewrite.py applied. Header of the original:
-- query 39 (two statements), Vertica tuned per query: the same answers as the generated query. The statistics are
-- computed only for the months the result uses (d_moy 4 and 5 of 1998), and grouped by w_warehouse_sk alone:
-- w_warehouse_name is determined by w_warehouse_sk and not part of the result.
-- generated text: same at every scale factor (checked: SF1, SF10, SF100), so this file serves all of them
with inv as
(select w_warehouse_sk,i_item_sk,d_moy
       ,stdev,mean, case mean when 0 then null else cast(stdev as double precision) /mean end cov
 from(select w_warehouse_sk,i_item_sk,d_moy
            ,stddev_samp(cast(inv_quantity_on_hand as double precision)) stdev,avg(cast(inv_quantity_on_hand as double precision)) mean
      from inventory
          ,item
          ,warehouse
          ,date_dim
      where inv_item_sk = i_item_sk
        and inv_warehouse_sk = w_warehouse_sk
        and inv_date_sk = d_date_sk
        and d_year =1998
        and d_moy in (4, 4+1)
      group by w_warehouse_sk,i_item_sk,d_moy) foo
 where case mean when 0 then 0 else cast(stdev as double precision) /mean end > 1)
select inv1.w_warehouse_sk,inv1.i_item_sk,inv1.d_moy,inv1.mean, inv1.cov
        ,inv2.w_warehouse_sk,inv2.i_item_sk,inv2.d_moy,inv2.mean, inv2.cov
from inv inv1,inv inv2
where inv1.i_item_sk = inv2.i_item_sk
  and inv1.w_warehouse_sk =  inv2.w_warehouse_sk
  and inv1.d_moy=4
  and inv2.d_moy=4+1
order by inv1.w_warehouse_sk,inv1.i_item_sk,inv1.d_moy,inv1.mean,inv1.cov
        ,inv2.d_moy,inv2.mean, inv2.cov
;
with inv as
(select w_warehouse_sk,i_item_sk,d_moy
       ,stdev,mean, case mean when 0 then null else cast(stdev as double precision) /mean end cov
 from(select w_warehouse_sk,i_item_sk,d_moy
            ,stddev_samp(cast(inv_quantity_on_hand as double precision)) stdev,avg(cast(inv_quantity_on_hand as double precision)) mean
      from inventory
          ,item
          ,warehouse
          ,date_dim
      where inv_item_sk = i_item_sk
        and inv_warehouse_sk = w_warehouse_sk
        and inv_date_sk = d_date_sk
        and d_year =1998
        and d_moy in (4, 4+1)
      group by w_warehouse_sk,i_item_sk,d_moy) foo
 where case mean when 0 then 0 else cast(stdev as double precision) /mean end > 1)
select inv1.w_warehouse_sk,inv1.i_item_sk,inv1.d_moy,inv1.mean, inv1.cov
        ,inv2.w_warehouse_sk,inv2.i_item_sk,inv2.d_moy,inv2.mean, inv2.cov
from inv inv1,inv inv2
where inv1.i_item_sk = inv2.i_item_sk
  and inv1.w_warehouse_sk =  inv2.w_warehouse_sk
  and inv1.d_moy=4
  and inv2.d_moy=4+1
  and inv1.cov > 1.5
order by inv1.w_warehouse_sk,inv1.i_item_sk,inv1.d_moy,inv1.mean,inv1.cov
        ,inv2.d_moy,inv2.mean, inv2.cov
;
