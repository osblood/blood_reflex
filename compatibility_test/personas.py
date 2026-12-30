#!/usr/bin/env python3
"""The same request asked as a persona, here and at the Rust service: the prompts that the models get, and the answers.

Real models answer, so a flow may differ from the other; the prompts may not. It costs about a cent.
"""
import concurrent.futures, difflib, sys
from service import NAME, RUST, call, running

REQUEST = "Which services does this machine run, and how many of them are not healthy?"
bad = 0


def check(what, ok, more=""):
    global bad
    bad += not ok
    print("ok " if ok else "BAD", what, more)


def last(service):
    """The place of the newest request that is kept."""
    got = call(service, "system", "model_request_list", {"req": {}})
    return max((r["seq"] for r in got), default=0)


def prompts(service, after):
    got = call(service, "system", "model_request_list", {"req": {}})
    return [r for r in got if r["seq"] > after and REQUEST in r["prompt"]]


def ask(service, more):
    return call(service, "compose", "compose_persona", {"req": {"persona": "", "request": REQUEST, **more}})


def both(more):
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        a, b = pool.map(lambda s: ask(s, more), (RUST, NAME))
    return a, b


with running():
    a, b = (call(s, "compose", "compose_personas", {}) for s in (RUST, NAME))
    check("the personas are the same", a == b, f"{len(a)}")
    marks = {s: last(s) for s in (RUST, NAME)}
    a, b = both({} if "--draft" in sys.argv else {"select_only": True})
    for name, r in (("rust", a), ("blood", b)):
        print("   ", name, r.get("status"), r.get("error"), [(p["module"], p["domains"]) for p in r.get("parts", [])], [(c["purpose"], c["model"], c["latency_ms"], c["error"]) for c in r.get("calls", [])], r.get("writer"))
    check("both choose", b.get("status") and b["status"] == a["status"] == "valid", b.get("error"))
    check("the same domains are offered", sorted(a["offered_domains"]) == sorted(b["offered_domains"]), f"{len(a['offered_domains'])} {len(b['offered_domains'])}")
    check("the same fields", sorted(a) == sorted(b))
    x, y = ({r["step"]: r["prompt"] for r in prompts(s, marks[s])} for s in (RUST, NAME))
    for step in x:
        if step not in y:
            print("    only at Rust:", step)
            continue
        d = [l for l in difflib.unified_diff(x[step].splitlines(), y[step].splitlines(), "rust", "blood", lineterm="", n=0) if "T" not in l[:14] or "(" not in l]
        check(f"the prompt of `{step}`", x[step] == y[step], f"{len(x[step])} characters" + "".join("\n      " + l[:300] for l in d[:12]))
sys.exit(bad > 0)
