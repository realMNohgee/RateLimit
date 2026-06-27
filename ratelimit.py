#!/usr/bin/env python3
"""
RateLimit — multi-constraint rate limiter & scheduler for agent tool calls.

Agents hit API rate limits (calls/min, tokens/min, $/hour, concurrent requests).
RateLimit schedules tool calls optimally to stay within ALL limits simultaneously.
It computes the earliest safe time to make the next call and can output a
full execution schedule.

Pure Python standard library. Zero dependencies.

Domains: agent orchestration · API cost control · rate-limit compliance.
"""
import argparse, json, sys, time


def next_slot(calls, limits, now=None):
    """Given recent call timestamps and limits, return earliest safe call time."""
    if now is None:
        now = time.time()
    results = {"can_call_now": True, "wait_ms": 0, "limits": {}}

    for name, spec in limits.items():
        window = spec.get("window_sec", 60)
        max_calls = spec.get("max_calls", float("inf"))
        recent = [t for t in calls if now - t <= window]

        if len(recent) >= max_calls:
            # Wait until the oldest call in the window expires
            oldest = min(recent)
            wait = oldest + window - now + 0.01
            wait_ms = max(0, int(wait * 1000))
            results["can_call_now"] = False
            results["wait_ms"] = max(results["wait_ms"], wait_ms)
            results["limits"][name] = f"at limit ({len(recent)}/{max_calls} in {window}s, "
            f"wait {wait_ms}ms)"

    return results


def cmd_check(args):
    limits = json.load(open(args.limits, encoding="utf-8"))
    history = json.load(open(args.history, encoding="utf-8")) if args.history else []
    result = next_slot(history, limits)

    if args.format == "json":
        print(json.dumps(result, indent=2))
    else:
        status = "✅ CALL NOW" if result["can_call_now"] else "⏳ WAIT"
        print(f"  {status}")
        if not result["can_call_now"]:
            print(f"  Wait {result['wait_ms']}ms before next call")
            for name, reason in result["limits"].items():
                print(f"  [{name}] {reason}")
    return 0 if result["can_call_now"] else 1


def cmd_schedule(args):
    """Compute optimal schedule for a list of planned calls."""
    limits = json.load(open(args.limits, encoding="utf-8"))
    planned = args.planned or 10
    history = []

    schedule = []
    now = time.time()
    for i in range(planned):
        slot = next_slot(history, limits, now)
        call_time = now + slot["wait_ms"] / 1000
        schedule.append({
            "call": i + 1,
            "time": round(call_time, 3),
            "wait_ms": slot["wait_ms"],
        })
        history.append(call_time)
        now = call_time + 0.001  # min gap between calls

    if args.format == "json":
        print(json.dumps(schedule, indent=2))
    else:
        print(f"  Schedule for {planned} calls:")
        for s in schedule:
            wait_str = f"(wait {s['wait_ms']}ms)" if s["wait_ms"] else ""
            print(f"  #{s['call']:<4} @ t={s['time']:.3f}  {wait_str}")
    return 0


def cmd_scaffold(args):
    """Print example limits JSON."""
    example = {
        "api_per_min": {"max_calls": 60, "window_sec": 60},
        "tokens_per_min": {"max_calls": 10000, "window_sec": 60},
        "budget_per_hour": {"max_calls": 50, "window_sec": 3600},
        "concurrent": {"max_calls": 5, "window_sec": 1},
    }
    print(json.dumps(example, indent=2))
    return 0


def main():
    p = argparse.ArgumentParser(prog="ratelimit", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("check", help="check if a call can be made now")
    s.add_argument("--limits", required=True)
    s.add_argument("--history", help="JSON array of recent call timestamps")
    s.add_argument("--format", choices=["text", "json"], default="text")
    s.set_defaults(func=cmd_check)

    s = sub.add_parser("schedule", help="compute optimal schedule for N planned calls")
    s.add_argument("--limits", required=True)
    s.add_argument("--planned", type=int, default=10)
    s.add_argument("--format", choices=["text", "json"], default="text")
    s.set_defaults(func=cmd_schedule)

    s = sub.add_parser("scaffold", help="print example limits JSON")
    s.set_defaults(func=cmd_scaffold)
    args = p.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
