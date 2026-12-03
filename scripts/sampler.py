#!/usr/bin/env python3
"""Host time series for the timeline of a run (load or power run): one line every
INTERVAL seconds until stopped (SIGTERM), read from /proc only, so it costs almost
nothing and is the same for both products.

Usage: sampler.py OUT.tsv [--interval 0.5] [--procs name,name] [--fs /data,/]

Columns (tab-separated, one header line):
  epoch_ms        time of the sample
  cpu_busy        jiffies of all CPUs not idle or iowait (cumulative, /proc/stat)
  cpu_total       jiffies of all CPUs (cumulative)
  cpu_iowait      jiffies waiting for I/O (cumulative)
  mem_used        bytes: MemTotal - MemAvailable
  page_cache      bytes: Cached
  major_faults    pgmajfault (cumulative, /proc/vmstat)
  disk_read       bytes read from the physical disks (cumulative, /proc/diskstats)
  disk_written    bytes written to the physical disks (cumulative)
  db_rss          bytes: resident memory of the database processes (--procs: command names)
  db_cpu          jiffies of the database processes (cumulative user + system)
  free_<n>        bytes free on each file system of --fs (statvfs), in that order: shows
                  spill files and loads filling the disk over time
Rates are differences of the cumulative columns; nothing is interpolated.
"""
import argparse
import os
import signal
import sys
import time


def disks():
    """Physical disks: /sys/block entries that are not loop, ram or device-mapper devices."""
    return {d for d in os.listdir("/sys/block") if not d.startswith(("loop", "ram", "dm-", "zram"))}


def cpu():
    f = open("/proc/stat").readline().split()[1:]
    v = [int(x) for x in f]
    idle, iowait = v[3], v[4]
    total = sum(v[:8])   # user nice system idle iowait irq softirq steal
    return total - idle - iowait, total, iowait


def meminfo():
    m = {}
    for line in open("/proc/meminfo"):
        k, v = line.split(":", 1)
        m[k] = int(v.split()[0]) * 1024
    return m["MemTotal"] - m["MemAvailable"], m["Cached"]


def major_faults():
    for line in open("/proc/vmstat"):
        if line.startswith("pgmajfault "):
            return int(line.split()[1])
    return 0


def disk_bytes(names):
    r = w = 0
    for line in open("/proc/diskstats"):
        f = line.split()
        if f[2] in names:
            r += int(f[5]) * 512
            w += int(f[9]) * 512
    return r, w


def db_usage(procs, page):
    rss = jiffies = 0
    if not procs:
        return 0, 0
    for pid in os.listdir("/proc"):
        if not pid.isdigit():
            continue
        try:
            stat = open(f"/proc/{pid}/stat").read()
            comm = stat[stat.index("(") + 1:stat.rindex(")")]
            if comm not in procs:
                continue
            rest = stat[stat.rindex(")") + 2:].split()
            jiffies += int(rest[11]) + int(rest[12])   # utime, stime
            rss += int(open(f"/proc/{pid}/statm").read().split()[1]) * page
        except (OSError, ValueError, IndexError):
            continue   # the process ended meanwhile
    return rss, jiffies


def free(path):
    try:
        st = os.statvfs(path)
        return st.f_bavail * st.f_frsize
    except OSError:
        return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--interval", type=float, default=0.5)
    ap.add_argument("--procs", default="")
    ap.add_argument("--fs", default="")
    a = ap.parse_args()
    procs = {p for p in a.procs.split(",") if p}
    fss = [p for p in a.fs.split(",") if p]
    names = disks()
    page = os.sysconf("SC_PAGE_SIZE")
    stop = []
    signal.signal(signal.SIGTERM, lambda *_: stop.append(1))
    signal.signal(signal.SIGINT, lambda *_: stop.append(1))
    with open(a.out, "w", buffering=1) as out:
        out.write("epoch_ms\tcpu_busy\tcpu_total\tcpu_iowait\tmem_used\tpage_cache\tmajor_faults"
                  "\tdisk_read\tdisk_written\tdb_rss\tdb_cpu"
                  + "".join(f"\tfree_{i + 1}" for i in range(len(fss))) + "\n")
        if fss:   # which file system each free_<n> column is
            open(a.out + ".fs", "w").write("".join(f"free_{i + 1}\t{p}\n" for i, p in enumerate(fss)))
        nxt = time.time()
        while not stop:
            busy, total, iowait = cpu()
            used, cached = meminfo()
            r, w = disk_bytes(names)
            rss, dbj = db_usage(procs, page)
            out.write(f"{int(time.time() * 1000)}\t{busy}\t{total}\t{iowait}\t{used}\t{cached}"
                      f"\t{major_faults()}\t{r}\t{w}\t{rss}\t{dbj}"
                      + "".join(f"\t{free(p)}" for p in fss) + "\n")
            nxt += a.interval
            time.sleep(max(0.0, nxt - time.time()))


if __name__ == "__main__":
    sys.exit(main())
