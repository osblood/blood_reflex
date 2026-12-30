#!/usr/bin/env python3
"""The two calls that ask a model to write: `check_autofix` and `run_visualize`, asked of the running hero_reflex (Rust) and of ours.

  pages.py [--model]     without: what needs no model, compared; with: one real repair on both and one real page on ours (a cent at most)

Nothing is stored in the Rust service. The flow and its run are in a new database of test_blood_reflex, which goes again.
"""
import json, subprocess, sys, time
from service import RUST, call, caller, plain, running, rust

GOOD = "flow main\nnode local\ninput n: int\n\nlist = [1, 2, in.n]\noutput numbers = list\noutput count = size(list)\n"
# A field that may be absent is used without a guard: the checker spells the repair out.
GUARD = "flow main\nnode local\ninput sid: u32\n\njob = hero_proc.jobs.job_get(sid=in.sid)\nx = job.pid + 1\noutput x = x\n"
BAD = "flow main\nnode local\n\njobs = hero_proc.jobs.job_lst()\noutput n = size(jobs)\n"


def slow(service, domain, method, params):
    if service == RUST:
        rust()
    r = subprocess.run([caller, "call", service, domain, method, json.dumps(params)], capture_output=True, text=True, timeout=600)
    return json.loads(r.stdout) if r.returncode == 0 else {"error": plain(r.stderr.strip())}


def fix(content, fmt="hflow", note=""):
    return "check", "check_autofix", {"req": {"content": content, "format": fmt, "note": note}}


def page(sid, **more):
    return "run", "run_visualize", {"req": {"run_sid": sid, "request": "", "profile": "", "tips": "", "templates": 0, **more}}


def main():
    wrong = 0
    with running() as blood:
        cases = [("right already", *fix(GOOD)), ("not a script", *fix("name = 'x'", "tomlflow")), ("json", *fix("{}", "json")), ("a guard", *fix(GUARD)), ("no such run", *page("zzzz")), ("no run", *page(""))]
        for name, *c in cases:
            a, b = slow(RUST, *c), slow(blood, *c)
            same = a == b
            wrong += not same
            print("same     " if same else "DIFFERENT", name, "->", str(b.get("error") or {k: b.get(k) for k in ("valid", "fixed", "model", "explanation")})[:170] if same else f"\n  rust  {json.dumps(a)[:900]}\n  blood {json.dumps(b)[:900]}")
        made = call(blood, "define", "flow_import", {"req": {"format": "hflow", "content": GOOD, "overwrite": True, "note": ""}})
        for n in ("7",):
            run = call(blood, "run", "run_flow", {"req": {"flow_sid": made["flow_sid"], "inputs": json.dumps({"n": int(n)}), "label": "Which numbers are there?"}})["run_sid"]
            done = call(blood, "run", "run_wait", {"req": {"run_sid": run, "timeout_ms": 9000}})
            assert done["status"] == "succeeded", done
        if "--model" in sys.argv:
            v = slow(blood, *page(run, tips="a table"))
            print("page:", json.dumps({k: v.get(k) for k in ("ok", "error", "request", "schema", "markdown", "html", "attempts", "cost_usd", "elapsed_ms")}, indent=1) if "error" in v else v)
            wrong += not v.get("ok") or "7" not in v["markdown"]
            asked = []
            for s in (RUST, blood):
                r = slow(s, *fix(BAD))
                print("repair:", s, {k: r.get(k) for k in ("valid", "fixed", "rounds", "model", "cost_usd", "explanation", "content", "error")})
                wrong += not r.get("valid")
                kept = call(s, "system", "model_request_list", {"req": {"since": None}})
                asked.append([k.get("prompt") for k in kept if "job_lst" in k.get("prompt", "")][:1] if isinstance(kept, list) else kept)
            print("the same prompt:", asked[0] == asked[1] and bool(asked[0]), [len(a[0]) for a in asked if a])
            for a, b in zip(asked[0][0].split("\n"), asked[1][0].split("\n")):
                if a != b: print("  rust ", a[:400], "\n  blood", b[:400])
            wrong += asked[0] != asked[1]
    print("wrong:", wrong)
    sys.exit(1 if wrong else 0)


main()
