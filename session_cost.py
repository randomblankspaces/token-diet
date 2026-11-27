#!/usr/bin/env python3
"""Show which Claude Code sessions ate your usage.

Reads the local transcripts in ~/.claude/projects/*/*.jsonl, sums the token
usage of every assistant turn, and prints the heaviest sessions with their
average context size per turn (the number that actually drains a plan).

    python3 session_cost.py            # top 10 sessions, last 7 days
    python3 session_cost.py --days 30 --top 20
    python3 session_cost.py --selftest
"""
import argparse, json, os, sys, time
from pathlib import Path

ROOT = Path(os.path.expanduser("~/.claude/projects"))


def session_stats(lines):
    """Return (turns, total_tokens, peak_context, first_user_text) for one transcript."""
    turns = total = peak = 0
    first = ""
    seen = set()
    for line in lines:
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        msg = rec.get("message") or {}
        if not first and rec.get("type") == "user" and isinstance(msg.get("content"), str):
            first = msg["content"].strip().replace("\n", " ")[:60]
        usage = msg.get("usage")
        if rec.get("type") != "assistant" or not usage:
            continue
        mid = msg.get("id")
        if mid in seen:  # one API response can be split over several lines
            continue
        seen.add(mid)
        ctx = sum(usage.get(k, 0) or 0 for k in
                  ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
        turns += 1
        total += ctx + (usage.get("output_tokens", 0) or 0)
        peak = max(peak, ctx)
    return turns, total, peak, first


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=float, default=7)
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not ROOT.exists():
        sys.exit(f"No transcripts found at {ROOT}")
    cutoff = time.time() - a.days * 86400
    rows = []
    for f in ROOT.glob("*/*.jsonl"):
        if f.stat().st_mtime < cutoff:
            continue
        with f.open(errors="replace") as fh:
            turns, total, peak, first = session_stats(fh)
        if turns:
            rows.append((total, turns, peak, f.parent.name, first))
    rows.sort(reverse=True)
    grand = sum(r[0] for r in rows)
    print(f"{len(rows)} sessions in the last {a.days:g} days, {grand/1e6:.1f}M tokens total\n")
    print(f"{'tokens':>8} {'turns':>5} {'avg ctx':>8} {'peak ctx':>8}  first message")
    for total, turns, peak, proj, first in rows[: a.top]:
        print(f"{total/1e6:7.1f}M {turns:5d} {total/turns/1e3:7.0f}k {peak/1e3:7.0f}k  {first or proj}")
    if rows:
        print("\nAvg ctx over ~100k means every turn re-sends a huge history: /compact or /clear sooner.")


def selftest():
    def turn(mid, inp, cache, out):
        return json.dumps({"type": "assistant", "message": {"id": mid, "usage": {
            "input_tokens": inp, "cache_read_input_tokens": cache, "output_tokens": out}}})
    lines = [json.dumps({"type": "user", "message": {"content": "fix the bug"}}),
             turn("a", 10, 990, 5), turn("a", 10, 990, 5),  # duplicate split line
             turn("b", 20, 1980, 10), "not json"]
    turns, total, peak, first = session_stats(lines)
    assert (turns, total, peak, first) == (2, 3015, 2000, "fix the bug"), (turns, total, peak, first)
    print("selftest ok")


if __name__ == "__main__":
    main()
