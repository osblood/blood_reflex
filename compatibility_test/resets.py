#!/usr/bin/env python3
"""Takes everything away from this service, never from the Rust one, and looks what is left."""
import sys, time
from service import call, running

FLOW = 'flow test_blood_reset "One call"\n\np = hero_proc.system.ping()\noutput p\n'
bad = 0


def say(what, ok, more=""):
    global bad
    bad += not ok
    print(f"{'ok ' if ok else 'BAD'} {what} {'' if ok else more}")


with running() as blood:
    assert blood.startswith("test_")
    made = call(blood, "define", "flow_import", {"req": {"format": "hflow", "content": FLOW, "overwrite": True, "note": ""}})
    run = call(blood, "run", "run_flow", {"req": {"flow_sid": made["flow_sid"], "inputs": "{}", "label": ""}})["run_sid"]
    call(blood, "run", "run_wait", {"req": {"run_sid": run, "timeout_ms": 5000}})
    limits = call(blood, "system", "system_limits", {})
    call(blood, "system", "system_limits_set", {"limits": {**limits, "max_steps": 77}})
    say("no target is refused", "name at least one" in str(call(blood, "system", "system_reset", {"targets": []})))
    r = call(blood, "system", "system_reset", {"targets": ["runs", "flows", "intent_runs", "overlays", "limits", "profiles", "cache"]})
    say("all is said", r.get("cleared", [])[:2] == ["runs: 1 removed", "flows: 1 removed (1 revisions, 1 plans)"] and r["skipped"] == [], r)
    print("   ", r)
    s = call(blood, "system", "system_status", {})
    say("nothing is left", s["flows"] == 0 and s["plans"] == 0 and "error" in call(blood, "run", "run_get", {"sid": run}), s)
    say("the limits are ours again", call(blood, "system", "system_limits", {}) == limits)
    say("the profiles are there", len(call(blood, "ai_profile", "ai_profile_list", {})) > 0)
print("all good" if not bad else f"{bad} bad")
sys.exit(1 if bad else 0)
