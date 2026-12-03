#!/usr/bin/env python3
"""Adjust a dsqgen-generated TPC-DS query so Firebolt accepts it and computes the same answers.

Usage: rewrite.py < query.sql > query_firebolt.sql

Rewrites (semantics-preserving, see README "Query changes"):
  1. "<date> + 30 days"  ->  "<date> + 30"           (date + integer adds days and stays a date;
     date + interval would return a timestamp)
  2. an output column alias used inside an ORDER BY expression is replaced by the
     expression it names (queries 36, 70, 86: "case when lochierarchy = 0 ...");
     Firebolt resolves aliases in ORDER BY only as a whole sort key
  3. integer / integer is divided as a decimal, as Vertica does (queries 21, 34, 73,
     78, 83: ratios); Firebolt truncates integer division and would compute other
     answers, so the numerator is cast to numeric
  4. "(select count(*) as item_cnt ... correlated ...) > 0"  ->  "exists (select * ...)"
     (query 41): the same text Vertica runs, so both products answer identical SQL
  5. stddev_samp(<integer column>) -> stddev_samp(cast(<column> as double precision))
     (queries 17, 39): Firebolt computes the standard deviation of REAL/DOUBLE input only;
     Vertica converts the integer to a float itself, so the value is the same
  6. cast(... as decimal(7,2)) -> cast(... as decimal(18,2)) (query 05: "cast(0 as
     decimal(7,2))" in a UNION with money columns): the schema declares every decimal(p,2)
     column decimal(18,2) (see ddl.py), and Firebolt does not unite decimals of other
     precision; same scale, same values
  7. every division "a / b" -> "cast(a as double precision) / b" (queries 11, 31, 36, 75
     and all other ratios): Firebolt keeps the scale of the decimal operand in a division
     (decimal(18,2) / decimal(18,2) = 0.33 for 1/3), so ratios lose their digits and
     comparisons such as "ratio > ..." pick other rows; Vertica keeps the digits.
     Dividing in double precision gives Vertica's values within the check tolerance.
     Integer ratios already cast to numeric by rewrite 3 stay exact decimals (query 78
     rounds them to 2 digits: 12/96 = 0.125 must round to 0.13, as in Vertica)
  8. avg(x) -> avg(cast(x as double precision)) (query 44 and all other averages):
     Firebolt returns the average of a decimal(18,2) column as decimal(18,2), so averages
     lose their digits and rankings by an average get ties Vertica does not have;
     averaging in double precision keeps the digits, as Vertica does
  9. coalesce(x, 0.0) -> coalesce(x, 0) (query 75: "ext_sales_price - coalesce(return_amt, 0.0)"):
     a literal with a decimal point is a DOUBLE in Firebolt (an exact numeric in Vertica), so
     the money value becomes a double (595.6199999999999 instead of 595.62) and UNION keeps
     rows Vertica removes as duplicates; with the integer 0 the result stays decimal(18,2).
     Same value
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from sqlrewrite import (code_mask, correlated_count_to_exists, days_to_integer,  # noqa: E402
                        decimal_division, inline_order_by_alias, matching_paren)

# integer columns / aliases that the 99 queries divide by another integer
INTEGER_NUMERATORS = ("inv_after", "household_demographics.hd_dep_count", "ss_qty",
                      "sr_item_qty", "cr_item_qty", "wr_item_qty")


def stddev_as_double(sql):
    mask = code_mask(sql)
    pattern = re.compile(r"\b(stddev_samp)\s*\(\s*([\w.]+)\s*\)", re.I)
    return pattern.sub(lambda m: f"{m.group(1)}(cast({m.group(2)} as double precision))"
                       if mask[m.start()] else m.group(0), sql)


def decimal_7_2_as_18_2(sql):
    mask = code_mask(sql)
    pattern = re.compile(r"\b(decimal|numeric)\s*\(\s*7\s*,\s*2\s*\)", re.I)
    return pattern.sub(lambda m: "decimal(18,2)" if mask[m.start()] else m.group(0), sql)


SQL_KEYWORDS = {"select", "from", "where", "and", "or", "not", "in", "exists", "on", "as", "case",
                "when", "then", "else", "end", "by", "having", "union", "all", "distinct", "is",
                "between", "like", "join", "with", "over", "partition", "order", "group", "limit"}


def left_operand_start(sql, mask, pos):
    """Start of the operand that ends just before position pos (a name, a number, a
    parenthesised expression or a function call), or None."""
    i = pos - 1
    while i >= 0 and sql[i].isspace():
        i -= 1
    if i < 0:
        return None
    if sql[i] == ")":
        depth = 0
        while i >= 0:
            if mask[i] and sql[i] == ")":
                depth += 1
            elif mask[i] and sql[i] == "(":
                depth -= 1
                if depth == 0:
                    break
            i -= 1
        if i < 0:
            return None
        # a function name before the "(" (also "abs (...)") belongs to the operand;
        # a keyword ("then (...)", "and (...)") does not
        e = i
        while e > 0 and sql[e - 1].isspace():
            e -= 1
        j = e
        while j > 0 and (sql[j - 1].isalnum() or sql[j - 1] in "_."):
            j -= 1
        if j < e and sql[j:e].lower() not in SQL_KEYWORDS:
            return j
        return i
    j = i + 1
    while j > 0 and (sql[j - 1].isalnum() or sql[j - 1] in "_."):
        j -= 1
    return j if j <= i else None


def division_as_double(sql):
    out, last = [], 0
    mask = code_mask(sql)
    for m in re.finditer(r"/\*.*?\*/", sql, re.S):   # block comments are not code
        for k in range(m.start(), m.end()):
            mask[k] = False
    for k, ch in enumerate(sql):
        if ch != "/" or not mask[k]:
            continue
        start = left_operand_start(sql, mask, k)
        if start is None or start < last:
            continue
        if re.fullmatch(r"cast\(.*\bas numeric\)", sql[start:k].strip(), re.I | re.S):
            continue   # integer ratio already exact as numeric (rewrite 3), as in Vertica
        out.append(sql[last:start])
        out.append(f"cast({sql[start:k].rstrip()} as double precision) ")
        last = k
    out.append(sql[last:])
    return "".join(out)


def avg_as_double(sql):
    mask = code_mask(sql)
    out, last = [], 0
    for m in re.finditer(r"\bavg\s*\(", sql, re.I):
        if not mask[m.start()]:
            continue
        open_at = m.end() - 1
        close_at = matching_paren(sql, mask, open_at)
        inner = sql[open_at + 1:close_at]
        if re.match(r"\s*distinct\b", inner, re.I):
            continue
        out.append(sql[last:open_at + 1])
        out.append(f"cast({avg_as_double(inner)} as double precision)")
        last = close_at
    out.append(sql[last:])
    return "".join(out)


def coalesce_zero_as_integer(sql):
    mask = code_mask(sql)
    pattern = re.compile(r"(\bcoalesce\s*\([^()]*?,\s*)0\.0+(\s*\))", re.I)
    return pattern.sub(lambda m: f"{m.group(1)}0{m.group(2)}" if mask[m.start()] else m.group(0), sql)


def rewrite(sql):
    sql = days_to_integer(sql)
    sql = inline_order_by_alias(sql, "lochierarchy")
    sql = decimal_division(sql, INTEGER_NUMERATORS)
    sql = correlated_count_to_exists(sql)
    sql = stddev_as_double(sql)
    sql = decimal_7_2_as_18_2(sql)
    sql = division_as_double(sql)
    sql = avg_as_double(sql)
    sql = coalesce_zero_as_integer(sql)
    return sql


if __name__ == "__main__":
    sys.stdout.write(rewrite(sys.stdin.read()))
