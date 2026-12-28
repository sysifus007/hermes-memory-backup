"""Aggregate WorkBuddy2API (wb2api) reverse-proxy usage.

Usage: python wb_usage.py [--dir <project dir>] [--date YYYY-MM-DD]
Defaults: C:/Users/Administrator/.gemini/antigravity/scratch/workbuddy2api-panel, today (local).
"""
import argparse
import collections
import datetime
import json
import os

DEFAULT_DIR = r"C:\Users\Administrator\.gemini\antigravity\scratch\workbuddy2api-panel"


def agg(rows):
    keys = ("q", "e", "p", "c", "t", "ch", "cm", "v")
    return {k: sum(r.get(k, 0) for r in rows) for k in keys}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=DEFAULT_DIR)
    ap.add_argument("--date", default=None)
    a = ap.parse_args()
    data = os.path.join(a.dir, "data")
    day = a.date or datetime.date.today().isoformat()

    u = json.load(open(os.path.join(data, "usage.json"), encoding="utf-8"))
    buckets = u.get("buckets", [])
    print("usage.json saved:", u.get("saved"), "| buckets:", len(buckets), "| day:", day)

    today = [b for b in buckets if b["s"].startswith("h:" + day)]
    if today:
        t = agg(today)
        hit = t["ch"] + t["cm"]
        print(
            "TODAY req=%d err=%d prompt=%d completion=%d total=%d cache_hit=%d (%.1f%%) v=%s"
            % (t["q"], t["e"], t["p"], t["c"], t["t"], t["ch"], 100.0 * t["ch"] / hit if hit else 0, round(t["v"], 2))
        )
        print("-- by hour --")
        for b in sorted(today, key=lambda x: x["s"]):
            print("  %s req=%d err=%d total=%d v=%s" % (b["s"][2:], b.get("q", 0), b.get("e", 0), b.get("t", 0), round(b.get("v", 0), 2)))
    else:
        print("no hourly buckets for", day)

    t = agg(buckets)
    print("ALL req=%d err=%d prompt=%d completion=%d total=%d" % (t["q"], t["e"], t["p"], t["c"], t["t"]))
    byday = collections.defaultdict(list)
    bymodel = collections.defaultdict(list)
    for b in buckets:
        s = b["s"]
        if s.startswith("h:"):
            byday[s[2:12]].append(b)
        bymodel[b.get("m", "?")].append(b)
    for d in sorted(byday):
        x = agg(byday[d])
        print("  day %s req=%d err=%d total=%d v=%s" % (d, x["q"], x["e"], x["t"], round(x["v"], 2)))
    for m, rows in bymodel.items():
        x = agg(rows)
        print("  model %s req=%d total=%d" % (m, x["q"], x["t"]))

    st = json.load(open(os.path.join(data, "state.json"), encoding="utf-8"))
    for uid, acc in (st.get("accounts") or {}).items():
        print("ACCOUNT %s credits=%s/%s expiring=%s" % (uid[:8], acc.get("credits"), acc.get("credits_total"), acc.get("credits_expiring")))
        for bk in acc.get("credits_expiry_buckets") or []:
            print("   expires %s remain=%s" % (bk.get("expires_at"), bk.get("remain")))
        tu = acc.get("token_usage") or {}
        print("   last_used=%s last_model=%s last_latency_ms=%s" % (tu.get("last_used_at"), tu.get("last_model"), tu.get("last_latency_ms")))

    rl = os.path.join(data, "request-logs", "requests-%s.jsonl" % day)
    if os.path.exists(rl):
        rows = [json.loads(l) for l in open(rl, encoding="utf-8") if l.strip()]
        ok = sum(1 for r in rows if r.get("ok"))
        print("request-logs %s: %d lines, %d ok, first=%s last=%s" % (day, len(rows), ok, rows[0].get("time"), rows[-1].get("time")))


if __name__ == "__main__":
    main()
