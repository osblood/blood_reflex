#!/usr/bin/env python3
"""Schedules of this service that start real runs: on the clock, when asked, and what holds them back."""
import sys, time
from service import call, running

FLOW = 'flow test_blood_tick "One call"\n\np = hero_proc.system.ping()\noutput p\n'
SLOW = 'flow test_blood_slow_tick "Takes a while"\n\nend = loop one(n=0) until item.n >= 40\n    max 50\n    delay 100ms\noutput n = end.n\n\nflow one "One"\ninput n: int\nm = n + 1\noutput n = m\n'
bad = 0


def say(what, ok, more=""):
    global bad
    bad += not ok
    print(f"{'ok ' if ok else 'BAD'} {what} {'' if ok else more}")


def save(blood, name, flow, policy, **more):
    return call(blood, "schedule", "schedule_save", {"req": {"name": name, "flow": flow, "inputs": "{}", "policy": policy, **more}})


def get(blood, name): return next(s for s in call(blood, "schedule", "schedule_list_full", {}) if s["name"] == name)


with running() as blood:
    for text in [FLOW, SLOW]:
        call(blood, "define", "flow_import", {"req": {"format": "hflow", "content": text, "overwrite": True, "note": ""}})
    p = {"cron": "", "interval_ms": 2000, "start_time": 0, "end_time": 0}
    print(str(save(blood, "test_blood_every", "test_blood_tick", p))[:300])
    save(blood, "test_blood_slow", "test_blood_slow_tick", p)
    save(blood, "test_blood_off", "test_blood_tick", p, enabled=False)
    run = call(blood, "schedule", "schedule_trigger", {"name": "test_blood_off"})
    r = call(blood, "run", "run_wait", {"req": {"run_sid": run, "timeout_ms": 5000}})
    say("asked for: it runs, also when it is off", r.get("status") == "succeeded" and r["label"] == "schedule:test_blood_off", r)
    time.sleep(5.5)
    s = get(blood, "test_blood_every")
    say("it fires every two seconds", 2 <= s["fired"] <= 4 and s["last_status"] in ("succeeded", "running"), s)
    s = get(blood, "test_blood_slow")
    say("not again while one goes on", s["fired"] <= 2, s)
    time.sleep(1.2)
    s = get(blood, "test_blood_off")
    say("how it ended is written down", s["last_status"] == "succeeded" and s["fired"] == 1, s)
    call(blood, "define", "flow_remove", {"flow_sid": next(f["sid"] for f in call(blood, "define", "flow_list_full", {}) if f["name"] == "test_blood_tick")})
    time.sleep(3)
    s = get(blood, "test_blood_every")
    say("without its flow it is refused, with the reason", s["last_status"] == "refused" and s["last_error"], s)
    print(s["last_error"])
print("all good" if not bad else f"{bad} bad")
sys.exit(1 if bad else 0)
