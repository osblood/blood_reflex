#!/usr/bin/env python3
"""Runs of this service that are stopped, killed, followed, or cut off by a crash of the service. The calls go to the real services."""
import concurrent.futures, json, subprocess, sys, time
import service
from service import call, caller, running

LONG = 'flow test_blood_long "Takes a while"\n\nend = loop one(n=0) until item.n >= 30\n    max 40\n    delay 100ms\noutput n = end.n\n\nflow one "One"\ninput n: int\np = hero_proc.system.ping()\nm = n + 1\n    after p\noutput n = m\n'
bad = 0


def say(what, ok, more=""):
    global bad
    bad += not ok
    print(f"{'ok ' if ok else 'BAD'} {what} {'' if ok else more}")


def begin(blood, text, inputs="{}"):
    made = call(blood, "define", "flow_import", {"req": {"format": "hflow", "content": text, "overwrite": True, "note": ""}})
    said = call(blood, "run", "run_flow", {"req": {"flow_sid": made.get("flow_sid", ""), "inputs": inputs, "label": ""}})
    if not said.get("run_sid"):
        sys.exit(f"it does not start: {made} {said}")
    return said["run_sid"]


def end_of(blood, run, ms=20000): return call(blood, "run", "run_wait", {"req": {"run_sid": run, "timeout_ms": ms}})
def kinds(blood, run): return [e["kind"] for e in call(blood, "run", "run_events", {"req": {"run_sid": run, "limit": 2000}})["events"]]


with running() as blood:
    run = begin(blood, LONG)
    time.sleep(1)
    before = time.time()
    now = call(blood, "run", "run_get", {"sid": run})["status"]
    say("it goes on", now == "running", now)
    r = call(blood, "run", "run_cancel", {"run_sid": run})
    say("a cancel is taken", r.get("status") == "cancelling" and r["cancel_requested"], r)
    r = end_of(blood, run)
    say("and ends it soon", r["status"] == "cancelled" and time.time() - before < 2, r)

    run = begin(blood, LONG)
    time.sleep(0.5)
    call(blood, "run", "run_kill", {"run_sid": run})
    r = end_of(blood, run)
    say("a kill ends it", r["status"] == "cancelled", r)
    say("a cancel of an ended run gives it as it is", call(blood, "run", "run_cancel", {"run_sid": run}).get("status") == "cancelled")

    run = begin(blood, LONG)
    say("a run that goes on is not removed", "cancel it first" in str(call(blood, "run", "run_remove", {"run_sid": run})))
    time.sleep(1.2)
    done = kinds(blood, run).count("iteration_finished")
    service.crash()
    r = end_of(blood, run)
    k = kinds(blood, run)
    say("after a crash it goes on where it was", r["status"] == "succeeded" and done > 3 and k.count("run_started") == 1 and k.count("recovered") >= 1, (r, done, k.count("recovered")))
    # The rounds are gone through again, but what they called is not called again (only one that had no answer yet).
    say("no call was made twice", 30 <= k.count("dispatch_sent") <= 31, k.count("dispatch_sent"))
    seqs = [e["seq"] for e in call(blood, "run", "run_events", {"req": {"run_sid": run, "limit": 2000}})["events"]]
    say("its events have one row of numbers", seqs == list(range(1, len(seqs) + 1)), seqs[-5:])

    run = begin(blood, LONG)
    time.sleep(0.6)
    call(blood, "run", "run_cancel", {"run_sid": run})
    service.crash()
    r = end_of(blood, run)
    say("one that had to stop is stopped after a crash", r["status"] == "cancelled", r)
    r = call(blood, "system", "system_recover", {})
    say("nothing is left to recover", r.get("runs_checked") == 0, r)

    runs = [begin(blood, LONG.replace("30", "10")) for _ in range(20)]
    with concurrent.futures.ThreadPoolExecutor(20) as pool:
        ends = [r["status"] for r in pool.map(lambda x: end_of(blood, x), runs)]
    say("twenty at the same time", ends == ["succeeded"] * 20, ends)
    say("none is active", call(blood, "system", "system_status", {})["runs_active"] == 0)
    say("they are removed", all(call(blood, "run", "run_remove", {"run_sid": x}) is True for x in runs))
    again = call(blood, "run", "run_rerun", {"run_sid": run})
    say("it can be run again", again.get("rerun_of") == run and end_of(blood, again["sid"])["status"] == "succeeded", again)

print("all good" if not bad else f"{bad} bad")
sys.exit(1 if bad else 0)
