#!/usr/bin/env python3
"""Minimal Firebolt client over HTTP: SQL on stdin, result rows on stdout.

Usage: fbq.py [--endpoint URL] [--database DB] [--set key=value ...] < file.sql

- The statements of the input (separated by ";" at the end of a line) are sent one
  after another, one HTTP request each (the HTTP API takes one statement per request).
- A line "-- fbq: key=value" sets a query setting for the following statements
  (e.g. query_label, statement_timeout); --set does the same for all of them.
  Settings travel as URL parameters, as the HTTP API expects.
- Rows are printed with "|" between the fields and an empty field for NULL, as
  "vsql -A -t" prints them, so the answers of both products can be compared.
- Output format JSONLines_Compact: a statement counts as done only when the server
  sends FINISH_SUCCESSFULLY; any error (also one inside an HTTP 200 body): the
  server's message on stderr, exit code 1.
Only the Python standard library is used.
"""
import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request


def statements(text, settings):
    """Yield (sql, settings) for every statement of the input."""
    buf = []
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("-- fbq:"):
            k, _, v = s[len("-- fbq:"):].strip().partition("=")
            settings[k.strip()] = v.strip()
            continue
        if s.startswith("--") or not s:
            continue
        buf.append(line)
        if s.endswith(";"):
            sql = "\n".join(buf).rstrip().rstrip(";")
            buf = []
            yield sql, dict(settings)
    if buf and "".join(buf).strip():
        yield "\n".join(buf), dict(settings)


def field(v):
    """One value as vsql -A prints it: NULL -> empty, numbers as the server's text."""
    if v is None:
        return ""
    if v is True:
        return "t"
    if v is False:
        return "f"
    if isinstance(v, (list, dict)):
        return json.dumps(v, separators=(",", ":"))
    return str(v)


def run(endpoint, database, sql, settings, out):
    """Send one statement; print its rows. True only if the server reports
    FINISH_SUCCESSFULLY: an error can arrive inside an HTTP 200 body (e.g.
    "Pipeline stuck"), as a line {"errors": [...], "message_type": "FINISH_WITH_ERRORS"}."""
    params = {"output_format": "JSONLines_Compact"}
    if database:
        params["database"] = database
    params.update(settings)
    url = endpoint.rstrip("/") + "/?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, data=sql.encode(), method="POST")
    ok, errors, http = False, [], 200
    try:
        r = urllib.request.urlopen(req, timeout=None)
    except urllib.error.HTTPError as e:
        r, http = e, e.code
    with r:
        for raw in r:
            line = raw.decode("utf-8", errors="replace").strip()
            if not line:
                continue
            try:
                # parse_float/parse_int=str: keep the numbers exactly as the server wrote them
                msg = json.loads(line, parse_float=str, parse_int=str)
            except ValueError:
                errors.append(line)
                continue
            if not isinstance(msg, dict):
                errors.append(line)
                continue
            if msg.get("errors"):
                errors.extend(e.get("description", json.dumps(e)) if isinstance(e, dict) else str(e)
                              for e in msg["errors"])
            kind = msg.get("message_type")
            if kind == "DATA":
                for row in msg.get("data", []):
                    out.write("|".join(field(v) for v in row) + "\n")
            elif kind == "FINISH_SUCCESSFULLY":
                ok = True
    if ok and not errors and http == 200:
        return True
    why = "; ".join(errors) or ("no FINISH_SUCCESSFULLY in the response" if http == 200 else "")
    sys.stderr.write(f"ERROR (HTTP {http}): {why}\nSQL: {sql[:300]}\n")
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--endpoint", default="http://127.0.0.1:3473")
    ap.add_argument("--database", default="")
    ap.add_argument("--set", action="append", default=[])
    a = ap.parse_args()
    settings = {}
    for kv in a.set:
        k, _, v = kv.partition("=")
        settings[k] = v
    out = sys.stdout
    for sql, st in statements(sys.stdin.read(), settings):
        if not run(a.endpoint, a.database, sql, st, out):
            sys.exit(1)
        out.flush()


if __name__ == "__main__":
    main()
