#!/usr/bin/env python3
"""Turn the toolkit's table DDL (tools/tpcds.sql) into Firebolt DDL.

Usage: ddl.py < tpcds.sql > tpcds_firebolt.sql

- char(n) / varchar(n) -> text (Firebolt stores both as TEXT; the data has no
  trailing blanks, so comparisons are unchanged)
- decimal(p,2) -> decimal(18,2): Firebolt keeps the precision of a decimal column
  in SUM and in products (sum of a decimal(7,2) column is a decimal(7,2) and
  overflows above 99,999.99); the same scale, so every value and answer stays the
  same, and 18 digits fit a 64-bit decimal
- columns without "not null" are declared "null" explicitly
- the "primary key (...)" line is dropped (Firebolt does not enforce keys); the
  table gets a PRIMARY INDEX (Firebolt's sort key) instead:
    fact tables: the date key and the item key (as recommended for fact tables:
                 the columns most queries filter and join on)
    dimensions:  their surrogate key (the toolkit's primary key)
- plain CREATE TABLE (Firebolt Core rejects CREATE DIMENSION TABLE; on one node
  FACT / DIMENSION would make no difference)
"""
import re
import sys

FACT_INDEX = {
    "store_sales": ["ss_sold_date_sk", "ss_item_sk"],
    "catalog_sales": ["cs_sold_date_sk", "cs_item_sk"],
    "web_sales": ["ws_sold_date_sk", "ws_item_sk"],
    "store_returns": ["sr_returned_date_sk", "sr_item_sk"],
    "catalog_returns": ["cr_returned_date_sk", "cr_item_sk"],
    "web_returns": ["wr_returned_date_sk", "wr_item_sk"],
    "inventory": ["inv_date_sk", "inv_item_sk"],
}


def convert(text):
    out = []
    for m in re.finditer(r"create table (\w+)\s*\((.*?)\n\);", text, re.S | re.I):
        table, body = m.group(1), m.group(2)
        cols, pk = [], []
        for line in body.split("\n"):
            s = line.strip().rstrip(",")
            if not s:
                continue
            k = re.match(r"primary key\s*\((.*)\)", s, re.I)
            if k:
                pk = [c.strip() for c in k.group(1).split(",")]
                continue
            name, rest = s.split(None, 1)
            rest = re.sub(r"\b(var)?char\s*\(\s*\d+\s*\)", "text", rest, flags=re.I)
            rest = re.sub(r"\bdecimal\s*\(\s*\d+\s*,\s*2\s*\)", "decimal(18,2)", rest, flags=re.I)
            rest = re.sub(r"\s+", " ", rest).strip()
            if not re.search(r"\bnot null\b", rest, re.I):
                rest += " null"
            cols.append(f"    {name:<28}{rest}")
        index = FACT_INDEX.get(table, pk)
        out.append(f"create table {table} (\n" + ",\n".join(cols) + "\n)"
                   + (f"\nprimary index {', '.join(index)}" if index else "") + ";\n")
    return "\n".join(out)


if __name__ == "__main__":
    sys.stdout.write(convert(sys.stdin.read()))
