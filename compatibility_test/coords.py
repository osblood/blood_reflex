#!/usr/bin/env python3
"""The Coordinator. What only reads or is refused, asked of both services: the same answers. With --live also whole sessions of
the test service.

  coords.py [--live]     --live: real models, a few small calls, and flows that only read

Nothing is started in the Rust service. The sessions are in a new database of test_blood_reflex, which goes again.
"""
import json, subprocess, sys, time
from service import RUST, call, running

GONE = "test_none"
SAME = [
    ("coord_run", {"req": {"prompt": ""}}), ("coord_run", {"req": {"prompt": " \n\t"}}), ("coord_run", {"req": {}}), ("coord_run", {}),
    ("coord_run", {"req": {"prompt": "", "mode": "dance"}}), ("coord_run", {"req": {"prompt": "", "budgets": {"max_substeps": -1}}}),
    ("coord_start", {"req": {"prompt": ""}}), ("coord_start", {"req": {"prompt": "  "}}), ("coord_plan", {"req": {"prompt": ""}}),
    ("coord_approve", {"req": {"session_sid": GONE, "approve": True, "feedback": ""}}), ("coord_approve", {"req": {"session_sid": GONE, "approve": False, "feedback": "x"}}),
    ("coord_approve", {"req": {"session_sid": "", "approve": True, "feedback": ""}}), ("coord_approve", {"req": {}}),
    ("coord_cancel", {"req": {"session_sid": GONE, "reason": ""}}), ("coord_cancel", {"req": {"session_sid": "", "reason": "x"}}), ("coord_cancel", {"req": {}}),
    ("coord_events", {"req": {"session_sid": GONE, "after_seq": 0, "limit": 0}}), ("coord_events", {"req": {"session_sid": "", "after_seq": 9, "limit": 1}}), ("coord_events", {"req": {}}),
    ("coord_session_get", {"sid": GONE}), ("coord_plan_get", {"sid": GONE}),
]
OVER = ("done", "partial", "failed", "cancelled", "awaiting_approval")


def wait(blood, sid, most=240):
    """The session when it is over, or where it waits for a person."""
    for _ in range(most):
        s = call(blood, "coordinator", "coord_session_get", {"sid": sid})
        if s.get("error") and "status" not in s or s["status"] in OVER: return s
        time.sleep(1)
    sys.exit(f"session {sid} does not end: {s['status']}")


def show(blood, s):
    print(f"  {s['status']}: {s['strategy']}, {s['total_cost_usd']:.4f} dollars, error {s['error']!r}, outputs {s['final_outputs_json'][:160]}")
    for e in call(blood, "coordinator", "coord_events", {"req": {"session_sid": s["sid"], "after_seq": 0, "limit": 0}}):
        print(f"    {e['seq']} {e['kind']} {e['task_id']} {e['message'][:140]}")


def approved(blood, sid):
    """The session after a person agreed. The call goes on until the end, so who asks may be gone before."""
    try: call(blood, "coordinator", "coord_approve", {"req": {"session_sid": sid, "approve": True, "feedback": ""}})
    except subprocess.TimeoutExpired: pass
    return wait(blood, sid)


def live(blood):
    """A session to its end, one that waits for a person and is refused, and one that is told to stop."""
    wrong = 0
    reads = {"allow_mutating": False, "allow_services": ["hero_proc"]}
    few = {"max_cost_usd": 0.25, "deadline_s": 200, "max_replans": 0}

    def begin(prompt, **more):
        s = call(blood, "coordinator", "coord_start", {"req": {"prompt": prompt, "fences": reads, "budgets": few, "use_cache": False, **more}})
        if "sid" not in s: sys.exit(f"coord_start: {s}")
        return s["sid"]

    def must(what, ok):
        nonlocal wrong
        wrong += not ok
        print(("  right " if ok else "  WRONG ") + what)

    print("one that waits, and is refused")
    s = wait(blood, begin("test_ How many services does hero_proc have? One output, named exactly: count.", require_approval=True))
    show(blood, s)
    must("it waits for a person", s["status"] == "awaiting_approval" and s["plan_sid"] != "")
    s = call(blood, "coordinator", "coord_approve", {"req": {"session_sid": s["sid"], "approve": False, "feedback": "test_ no"}})
    s = s.get("session", s)
    must("refused", s.get("status") == "cancelled" and s.get("error") == "rejected at approval gate: test_ no")
    again = call(blood, "coordinator", "coord_approve", {"req": {"session_sid": s["sid"], "approve": True, "feedback": ""}})
    must("only once", "is in status Cancelled, not awaiting_approval" in str(again))

    print("one that is told to stop")
    sid = begin("test_ How many jobs does hero_proc have?")
    s = call(blood, "coordinator", "coord_cancel", {"req": {"session_sid": sid, "reason": "test_ stop"}})
    must("cancelled", s.get("status") == "cancelled" and s.get("error") == "test_ stop")

    print("one to its end")
    s = wait(blood, begin("test_ How many services does hero_proc have? One output, named exactly: count."))
    show(blood, s)
    must("done", s["status"] == "done")

    two = "test_ Two independent counts in parallel, each a task of its own: how many services does hero_proc have, and how many jobs does hero_proc have? Outputs, named exactly: services, jobs."
    print("one that waits, and is agreed to")
    s = wait(blood, begin(two, require_approval=True, prefer_static=True))
    must("a plan of tasks", s["strategy"] == "static_dag")
    s = approved(blood, s["sid"])
    show(blood, s)
    run = call(blood, "run", "run_get", {"sid": s["top_run_sid"]}) if s["top_run_sid"] else {}
    must("done, as one run", s["status"] == "done" and s["top_flow_sid"] != "" and "error" not in run)
    must("the outputs by name", {"services", "jobs"} <= set(json.loads(s["final_outputs_json"] or "{}")))

    print("contract only: no value comes back")
    s = wait(blood, begin(two, require_approval=True, prefer_static=True, contract_only=True))
    s = approved(blood, s["sid"])
    show(blood, s)
    # As Rust: the outputs are looked for although a sealed run gives none, so it fails after a run that did well.
    must("no values, and so no outputs", s["status"] == "failed" and "status=succeeded" in s["error"] and "missing_outputs" in s["error"] and s["contract_only"] and s["final_outputs_json"] == "" and s["payload_ref"] == "")
    return wrong


def main():
    wrong = 0
    with running() as blood:
        for method, params in SAME:
            a, b = call(RUST, "coordinator", method, params), call(blood, "coordinator", method, params)
            if a != b:
                wrong += 1
                print(f"{method} {json.dumps(params)}\n  rust  {a}\n  blood {b}")
        print(f"{len(SAME)} calls, {wrong} different")
        if "--live" in sys.argv: wrong += live(blood)
    sys.exit(wrong > 0)


main()
