#!/usr/bin/env python3
"""Before this service takes the place of hero_reflex: a copy of all the files of the running one (rows, log, key), laid out as
~/hero/var, this service on it, and the same questions to both. Then a plan that Rust made and signed is run here, and
what was written is there after a crash. The Rust service is only read, but for one flow test_blood_takeover, which is deleted again.
"""
import contextlib, json, shutil, sqlite3, sys, time
import runs, service
from service import RUST, call, running

var = service.home / "hero/var"
copy = service.data / "takeover"
bad = []


def same(what, a, b):
    print("same " if a == b else "DIFFERENT", what, "" if a == b else f"\n   Rust {json.dumps(a)[:400]}\n   here {json.dumps(b)[:400]}")
    if a != b:
        bad.append(what)


def copy_all():
    shutil.rmtree(copy, ignore_errors=True)
    for f in ["osis/hero_reflex.sqlite", "osis/hero_logger.sqlite", *[f"hero_logger/days/{p.name}" for p in (var / "hero_logger/days").glob("*.sqlite")]]:
        (copy / f).parent.mkdir(parents=True, exist_ok=True)
        with contextlib.closing(sqlite3.connect(f"file:{var / f}?mode=ro", uri=True)) as a, contextlib.closing(sqlite3.connect(copy / f)) as b:
            a.backup(b)
    shutil.copytree(var / RUST, copy / RUST, ignore=shutil.ignore_patterns("*.sock"))


def main():
    waits = [call(RUST, "schedule", "schedule_list_full", {}), call(RUST, "run", "run_query", {"req": {"flow_name": "", "status": ["queued", "running", "cancelling"], "since": 0, "limit": 50, "offset": 0}})]
    if waits != [[], []]:
        sys.exit("not now: the running service has schedules or runs that go on, and a copy of it would do them too")
    text = 'flow test_blood_takeover "Test of the takeover"\n\ninput n: int = 20\n\na = n * 2\noutput a\n'
    flow = call(RUST, "define", "flow_import", {"req": {"format": "hflow", "content": text, "overwrite": True, "note": ""}})["flow_sid"]
    real = service.start

    def start():
        service.base = copy
        real()

    try:
        plan = call(RUST, "run", "run_flow", {"req": {"flow_sid": flow, "inputs": "{}", "label": ""}})
        old = call(RUST, "run", "run_wait", {"req": {"run_sid": plan["run_sid"], "timeout_ms": 20000}})
        time.sleep(2)  # its log lines
        copy_all()
        until = call(RUST, "logging", "log_find", {"query": {"src": "", "limit": 1}})["entries"][0]["seq"]
        service.start = start
        with running() as blood:
            both = lambda what, d, m, p: same(what, call(RUST, d, m, p), call(blood, d, m, p))
            both("the flows", "define", "flow_overview", {"req": {"query": ""}})
            both("the last runs", "run", "run_query", {"req": {"flow_name": "", "status": [], "since": 0, "limit": 500, "offset": 0}})
            both("a run with all of it", "run", "run_get", {"sid": old["sid"]})
            both("its events", "run", "run_events", {"req": {"run_sid": old["sid"], "limit": 500}})
            both("limits", "system", "limits_get", {})
            both("AI profile", "ai_profile", "ai_profile_active_get", {})
            both("event rules", "eventmgt", "trigger_list_full", {})
            for q in [{"src": RUST, "limit": 50}, {"src": "", "level_min": "warn", "limit": 50}, {"src": "", "contains": "error", "limit": 20}]:
                a, b = (call(s, "logging", "log_find", {"query": {**q, "before_seq": until}}) for s in (RUST, blood))
                keep = lambda x: x.get("entries", [x])
                same(f"log lines {q}", keep(a), keep(b))
                print("     ", len(keep(a)), "lines")
            days = [[(d["date"], d["rows"]) for d in call(s, "logging", "day_list", {})[1:]] for s in (RUST, blood)]
            same("days of the log", *days)
            new = call(blood, "run", "run_start", {"req": {"plan_sid": old["plan_sid"], "inputs": "{}", "label": ""}})
            end = call(blood, "run", "run_wait", {"req": {"run_sid": new.get("sid", ""), "timeout_ms": 20000}})
            same("a plan that Rust signed runs", "succeeded", end.get("status", end))
            print("     ", old["sid"], "in Rust,", new.get("sid"), "here")
            service.crash()
            same("it is there after a crash", end, call(blood, "run", "run_get", {"sid": new["sid"]}))
    finally:
        runs.P = "test_blood_takeover"
        runs.clean(RUST)
        shutil.rmtree(copy, ignore_errors=True)
    print("all good" if not bad else f"{len(bad)} DIFFERENT: {bad}")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
