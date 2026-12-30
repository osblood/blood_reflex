#!/usr/bin/env python3
"""The lists of flows and runs over real data: a copy of the database of the running hero_reflex, and the same questions to both.
The Rust service is only read. What began or ended there after the copy is left out."""
import contextlib, json, os, sqlite3, sys, time
import service
from service import RUST, call, running

source = service.home / "hero/var/osis/hero_reflex.sqlite"
Q = lambda **p: ("run", "run_query", {"req": {"flow_name": "", "status": [], "since": 0, "limit": 50, "offset": 0, **p}})
O = lambda **p: ("define", "flow_overview", {"req": {"query": "", **p}})
V = lambda **p: ("run", "run_overview", {"req": {"flow_name": "", "since": 0, "until": 0, **p}})


def sid(x):
    return x.get("sid") or x.get("run_sid")


def main():
    # The copy would do what waits in it, a second time.
    waits = call(RUST, "schedule", "schedule_list_full", {}), call(RUST, "eventmgt", "trigger_list_full", {}), call(RUST, *Q(status=["queued", "running", "cancelling"]))
    if waits != ([], [], []):
        sys.exit("not now: the running service has schedules, triggers or runs that go on, and a copy of it would do them too")
    real = service.start

    def start():  # on the copy
        with contextlib.closing(sqlite3.connect(f"file:{source}?mode=ro", uri=True)) as a, contextlib.closing(sqlite3.connect(service.base)) as b:
            a.backup(b)
        real()

    service.start = start
    bad = total = 0
    with running() as blood:
        now = int(time.time())
        names = [r["flow_name"] for r in call(RUST, *Q(limit=400))]
        often = sorted(set(names), key=names.count)[-3:]
        asks = [Q(), Q(limit=5), Q(limit=20, offset=30), Q(limit=500), Q(status=["failed"]), Q(status=["failed", "cancelled"], limit=100), Q(status=["cancelled"]), Q(status=["unknown"]), Q(since=now - 3600), Q(since=now - 86400, limit=100),
                Q(since=now + 999), Q(offset=100000), *[Q(flow_name=n) for n in often], *[Q(flow_name=n, status=["succeeded"], limit=3) for n in often], Q(flow_name="test_none"),
                O(), O(limit=20), O(query="test"), O(query=often[0].replace("_", " ")), O(archived=True), O(folder="none"), V(), V(limit=100), V(per_flow=True), ("system", "system_stats", {})]
        for d, m, p in asks:
            t0 = time.time(); a = call(RUST, d, m, p); t1 = time.time(); b = call(blood, d, m, p); t2 = time.time()
            total += 1
            if a != b:
                bad += 1
                print("DIFFERENT", m, json.dumps(p))
                if isinstance(a, list) and isinstance(b, list):
                    x, y = {sid(r): r for r in a}, {sid(r): r for r in b}
                    print("   only in Rust", [k for k in x if k not in y][:8], "only here", [k for k in y if k not in x][:8], "other order" if x == y else "")
                    for k in [k for k in x if k in y and x[k] != y[k]][:3]:
                        print("   ", k, {f: (x[k].get(f), y[k].get(f)) for f in x[k] if x[k].get(f) != y[k].get(f)})
                else:
                    print("   ", json.dumps(a)[:300], "|", json.dumps(b)[:300])
            print(f"{'  ' if a == b else '✗ '}{m} {json.dumps(p['req']) if 'req' in p else ''}: Rust {(t1 - t0) * 1000:.0f} ms, here {(t2 - t1) * 1000:.0f} ms, {len(a) if isinstance(a, list) else ''}")
    print(f"{total - bad} of {total} the same")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
