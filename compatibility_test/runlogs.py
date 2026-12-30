#!/usr/bin/env python3
"""What a run writes in the log, in the running hero_reflex (Rust) and in this service: the line when it starts, and those of a
run with `trace`. The runs of the Rust service are deleted again; its log lines stay until its log is cleaned.

  runlogs.py
"""
import re, sys, time
import runs
from service import RUST, call, running

runs.FLOWS = {
    "log_ok": (runs.FLOWS["call"][0], {}, {"trace": True}),
    "log_bad": (runs.FLOWS["guarded"][0], {}, {"trace": True}),
    "log_quiet": (runs.FLOWS["call"][0], {}, {}),
}


def lines(service, name):
    """The lines of one run, without what differs from run to run."""
    said, _, run = runs.one(service, name)
    assert run, said
    time.sleep(1.5)
    found = []
    for src in ("reflex.flow", "hero_reflex.flow"):
        page = call(service, "logging", "log_find", {"query": {"src": src, "tags": [f"run:{run}"], "limit": 200}})
        found += sorted(page["entries"], key=lambda e: e["seq"])
    out = []
    for e in found:
        text = re.sub(r"plan [0-9a-f]{64}", "plan HASH", e["message"].replace(run, "RUN"))
        tags = sorted(t.replace(run, "RUN") for t in e["tags"] if not t.startswith("from_flow:"))
        out.append((e["src"], e["level"], re.sub(r" duration_ms=\d+", "", text), tags))
    return out


def main():
    bad = 0
    with running() as blood:
        try:
            for n in runs.FLOWS:
                a, b = lines(RUST, n), lines(blood, n)
                print("same     " if a == b else "DIFFERENT", n, len(a), len(b))
                if a != b:
                    bad += 1
                    for x in a:
                        if x not in b: print("   only Rust", x)
                    for x in b:
                        if x not in a: print("   only here", x)
        finally:
            runs.clean(RUST)
    return bad


if __name__ == "__main__":
    sys.exit(main())
