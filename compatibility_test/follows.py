#!/usr/bin/env python3
"""Live streams over a real connection, through hero_router as a screen has them: a run is followed from its start to its end, and the
log while a line is written, in the running hero_reflex (Rust) and here. The events and their data have to be the same.
What this makes in the Rust service is deleted again; a line in its log cannot be, and is named test_blood_follow."""
import json, pathlib, subprocess, sys, threading, time
from service import RUST, call, running

P = "test_blood_follow"
router = pathlib.Path.home() / "hero/var/sockets/local/hero_router/rpc.sock"
# Long enough to be followed from its first steps.
FLOW = f"""flow {P} "Test follow"

input xs: [int] = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 94, 95, 96, 97, 98, 99, 100]

out = each xs -> one(n=item)
    parallel 1
    mode collect
end = 'done'
    after out
output out
output end

flow one "One"
input n: int
p = hero_proc.system.ping()
m = n * 10
    after p
output m
"""


class Stream(threading.Thread):
    """Reads one stream until it ends, as curl gets it."""

    def __init__(self, service, domain, query):
        super().__init__(daemon=True)
        self.events = []
        self.curl = subprocess.Popen(["curl", "-sN", "--max-time", "30", "--unix-socket", router, f"http://x/local/{service}/api/{domain}/events?{query}"], stdout=subprocess.PIPE, text=True)
        self.start()

    def run(self):
        name, data = "", ""
        for line in self.curl.stdout:
            line = line.rstrip("\n")
            if line.startswith("event:"):
                name = line[6:].strip()
            elif line.startswith("data:"):
                data += line[5:].strip()
            elif not line and (name or data):
                self.events.append((name, data))
                name, data = "", ""


def shape(x):
    """The names and types in the data of an event: times and ids differ."""
    if isinstance(x, dict):
        return {k: shape(v) for k, v in sorted(x.items())}
    return type(x).__name__ if not isinstance(x, list) else [shape(v) for v in x[:1]]


def a_run(service):
    made = call(service, "define", "flow_import", {"req": {"format": "hflow", "content": FLOW, "overwrite": True, "note": ""}})
    run = call(service, "run", "run_flow", {"req": {"flow_sid": made["flow_sid"], "inputs": "{}", "label": ""}})["run_sid"]
    s = Stream(service, "run", f"run_sid={run}")
    call(service, "run", "run_wait", {"req": {"run_sid": run, "timeout_ms": 20000}})
    s.join(20)
    ended = not s.is_alive()
    s.curl.kill()
    stored = call(service, "run", "run_events", {"req": {"run_sid": run, "limit": 2000}})["events"]
    seen = [json.loads(d) for n, d in s.events if n == "run.event"]
    told = {e["seq"] for e in seen}
    # Who comes in the middle gets what follows; from its first event on nothing may be missing.
    missing = [e["seq"] for e in stored if told and e["seq"] >= min(told) and e["seq"] not in told]
    return {"ended": ended, "last": s.events[-1][0] if s.events else "nothing", "missing": missing, "some": len(seen) > 0,
            "event": shape(seen[-1]) if seen else None}, len(seen)


def a_log(service):
    s = Stream(service, "logging", f"src={P}")
    time.sleep(1)
    said = call(service, "logging", "log_insert", {"entry": {"src": P, "level": "info", "message": "a line"}})
    time.sleep(3)
    s.curl.kill()
    return {"written": "error" not in said if isinstance(said, dict) else True, "said": said if isinstance(said, dict) and "error" in said else None, "names": sorted({n for n, _ in s.events}), "data": [shape(json.loads(d)) for n, d in s.events if n == "log.batch"][:1]}


def many(service, n):
    """`n` callers follow the same run: each has to see its end."""
    flow = call(service, "define", "flow_import", {"req": {"format": "hflow", "content": FLOW, "overwrite": True, "note": ""}})["flow_sid"]
    run = call(service, "run", "run_flow", {"req": {"flow_sid": flow, "inputs": "{}", "label": ""}})["run_sid"]
    all_ = [Stream(service, "run", f"run_sid={run}") for _ in range(n)]
    for s in all_:
        s.join(20)
        s.curl.kill()
    return sum(bool(s.events) and s.events[-1][0] == "run.done" for s in all_)


def clean(service):
    for o in call(service, "define", "flow_overview", {"req": {"query": P, "limit": 50}}) or []:
        if o["name"].startswith(P):
            for r in call(service, "run", "run_query", {"req": {"flow_name": o["name"], "status": [], "since": 0, "limit": 50}}):
                call(service, "run", "run_remove", {"run_sid": r["sid"]})
            for p in call(service, "check", "plan_find", {"params": {"flow_sid": {"op": "eq", "value": o["sid"]}}}) or []:
                call(service, "check", "plan_delete", {"sid": p})
            call(service, "define", "flow_remove", {"flow_sid": o["sid"]})


def main():
    bad = 0
    with running() as blood:
        time.sleep(6)  # the router has to see the service first
        try:
            for name, what in (("run", a_run), ("log", a_log)):
                rust, here = what(RUST), what(blood)
                a, b = (rust[0], here[0]) if name == "run" else (rust, here)
                bad += a != b
                print("same" if a == b else "DIFFERENT", name, "" if a == b else f"\n   Rust {json.dumps(a)}\n   here {json.dumps(b)}", rust[1] if name == "run" else a["names"], here[1] if name == "run" else b["names"])
                print("    ", json.dumps(b)[:600])
            got = many(blood, 50)
            bad += got != 50
            print(f"{got} of 50 callers of one run saw its end")
        finally:
            clean(RUST)
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
