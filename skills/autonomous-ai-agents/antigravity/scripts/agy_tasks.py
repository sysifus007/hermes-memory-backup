"""List Antigravity (反重力) tasks, or dump recent steps of one conversation.

Usage:
  python agy_tasks.py [N]                      # recent tasks (default 20)
  python agy_tasks.py --conv <id-prefix> [--steps 5]
"""
import argparse
import datetime
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path.home() / ".gemini" / "antigravity"
SUMMARIES = ROOT / "conversation_summaries.db"
CONV_DIR = ROOT / "conversations"
TEXT = re.compile(r"[\u4e00-\u9fffA-Za-z0-9][^\x00-\x1f\"]{6,}")


def ro(path):
    return sqlite3.connect(f"file:{path}?mode=ro", uri=True)


def list_tasks(n):
    c = ro(SUMMARIES)
    q = """select last_modified_time, status, step_count, title, conversation_id,
                  workspace_uris, not_fully_idle, killed
           from conversation_summaries order by last_modified_time desc limit ?"""
    for ts, status, steps, title, cid, ws, busy, killed in c.execute(q, (n,)):
        flags = [status] if status != "CASCADE_RUN_STATUS_IDLE" else []
        if busy:
            flags.append("BUSY")
        if killed:
            flags.append("KILLED")
        print(f"{ts}  {steps:>4} steps  {title or '(untitled)'}  [{cid[:8]}] {' '.join(flags)}")
        print(f"        ws: {(ws or '')[:120]}")
    known = {r[0] for r in c.execute("select conversation_id from conversation_summaries")}
    for db in sorted(CONV_DIR.glob("*.db"), key=lambda p: p.stat().st_mtime, reverse=True):
        if db.stem in known:
            continue
        mt = datetime.datetime.fromtimestamp(db.stat().st_mtime).isoformat(timespec="seconds")
        print(f"{mt}  (local mtime) unindexed conversation: {db.stem}  (likely open/in progress)")


def dump(prefix, steps):
    path = CONV_DIR / f"{prefix}.db"
    if not path.exists():
        hits = [p for p in CONV_DIR.glob("*.db") if p.stem.startswith(prefix)]
        if not hits:
            sys.exit(f"no conversation db matching {prefix}")
        path = hits[0]
    c = ro(path)
    rows = c.execute(
        "select idx, step_type, step_payload from steps order by idx desc limit ?", (steps,)
    ).fetchall()
    print(f"== {path.stem} (last {len(rows)} steps)")
    for idx, st, payload in reversed(rows):
        chunks = TEXT.findall((payload or b"").decode("utf-8", "ignore"))
        if chunks:
            print(f"--- step {idx} (type {st}) ---")
            print(" | ".join(chunks[:40])[:1500])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("n", nargs="?", type=int, default=20)
    ap.add_argument("--conv")
    ap.add_argument("--steps", type=int, default=5)
    a = ap.parse_args()
    if a.conv:
        dump(a.conv, a.steps)
    else:
        list_tasks(a.n)


if __name__ == "__main__":
    main()
