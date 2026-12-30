#!/usr/bin/env python3
"""The same changes of flows in the running hero_reflex (Rust) and in this service, and every difference in what comes of them.

  changes.py

The flows are named test_blood_chg_*. All that this makes in the Rust service (flows, their revisions and plans) is deleted again,
also after an error. It stops at the start when such flows are there already.
"""
import json, sys
from service import RUST, call, running

P = "test_blood_chg_"
LEAF = f'flow {P}leaf "A leaf"\n\ntags one, two\n\ninput n: int\n\ndouble = n * 2\n\noutput n = double\n'
MID = f'flow {P}mid "Runs the leaf"\n\ninput n: int\n\ngot = {P}leaf(n: n)\n\noutput n = got.n\n'
TOP = f'flow {P}top "Runs the middle"\n\ninput n: int\n\ngot = {P}mid(n: n)\nmore = got.n + 1\n\noutput n = more\n'
BROKEN = f'flow {P}broken "Cannot be read"\n\nx = (1 +\n\noutput x = x\n'


def d(m, **p): return ("define", m, p)
def imp(text, over=False, note="", form="hflow"): return d("flow_import", req={"format": form, "content": text, "overwrite": over, "note": note})
def look(name): return d("flow_get", sid="@" + name)
def revs(name): return d("flow_revision_list_by_flow", flow_sid="@" + name)


STEPS = [
    imp(LEAF, note="first"), look("leaf"), imp(LEAF), imp(LEAF, True, "the same again"), revs("leaf"),
    imp(MID), imp(TOP), imp(BROKEN), imp("flow\n"), imp(LEAF.replace(P + "leaf", "Bad-Name")), imp("{}", form="json"),
    ("check", "check_flow", {"flow_sid": "@top"}), look("top"),
    d("flow_caller_list", name=P + "leaf"),
    # A change of the leaf checks those that run it again.
    imp(LEAF.replace("n * 2", "n * 3"), True, "three times"), look("mid"), look("top"), revs("leaf"),
    imp(LEAF.replace("output n = double", "output m = double"), True, "another output"), look("mid"), look("top"),
    imp(LEAF, True, "back"), look("mid"), look("top"),
    d("flow_layout_set", req={"flow_sid": "@leaf", "layout": [{"step": "double", "x": 10.5, "y": 20.0}, {"step": "gone", "x": 1.0, "y": 2.0}]}), look("leaf"),
    imp(LEAF.replace("A leaf", "Another title"), True), look("leaf"),
    d("flow_tag", req={"flow_sids": ["@leaf", P + "mid"], "add": ["Big Flow", "one"], "remove": ["two"]}), look("leaf"), look("mid"),
    d("flow_tag", req={"flow_sids": ["@leaf"], "set": ["x"]}), d("flow_tag", req={"flow_sids": ["@leaf"], "set": ["x"]}),
    d("flow_tag", req={"flow_sids": ["@leaf", "nothing"], "add": ["y"]}), d("flow_tag", req={"flow_sids": ["@leaf"], "add": ["9lives"]}), revs("leaf"),
    d("flow_step_upsert", req={"flow_sid": "@leaf", "step": {"id": "extra", "kind": "transform", "expr": "double + 1"}}),
    d("flow_step_upsert", req={"flow_sid": "@leaf", "step": {"id": "Extra", "kind": "transform", "expr": "1"}}),
    d("flow_step_rename", req={"flow_sid": "@leaf", "from": "double", "to": "twice"}),
    d("flow_step_rename", req={"flow_sid": "@leaf", "from": "double", "to": "again"}), d("flow_step_rename", req={"flow_sid": "@leaf", "from": "twice", "to": "extra"}),
    d("flow_step_rename", req={"flow_sid": "@leaf", "from": "twice", "to": "in"}),
    d("flow_step_remove", req={"flow_sid": "@leaf", "step_id": "twice", "cascade": False}), d("flow_step_remove", req={"flow_sid": "@leaf", "step_id": "nope", "cascade": False}),
    d("flow_step_remove", req={"flow_sid": "@leaf", "step_id": "twice", "cascade": True}), look("mid"), imp(LEAF, True, "whole again"),
    d("flow_clone", req={"flow_sid": "@leaf", "name": P + "copy"}), d("flow_clone", req={"flow_sid": "@leaf", "name": P + "mid"}), d("flow_clone", req={"flow_sid": "@leaf", "name": "No Good"}),
    d("flow_rename", req={"flow_sid": "@leaf", "name": P + "renamed", "update_callers": False}), d("flow_rename", req={"flow_sid": "@leaf", "name": P + "mid", "update_callers": True}),
    d("flow_rename", req={"flow_sid": "@leaf", "name": P + "renamed", "update_callers": True}), look("mid"), look("top"), revs("mid"),
    d("flow_remove", flow_sid="@leaf"), d("flow_delete", sid="@leaf"), d("flow_remove", flow_sid="hero_reflex/flows/nothing"),
    ("check", "check_document", {"req": {"format": "hflow", "content": TOP.replace("more = got.n + 1", "more = got.n + 2"), "save": True}}), look("top"), revs("top"),
    ("check", "check_document", {"req": {"format": "hflow", "content": TOP.replace("got.n + 1", "'a' + 1"), "save": True}}), look("top"),
    d("flow_overview", req={"query": P + "top", "outline": False}), d("flow_overview", req={"query": "runs middle chg", "folder": "", "outline": True}),
    d("flow_remove", flow_sid="@copy"), look("copy"), d("flow_remove", flow_sid="@top"), d("flow_remove", flow_sid="@mid"), d("flow_remove", flow_sid="@leaf"),
]
SKIP = {"created_at", "updated_at", "duration_us", "saved_at", "catalog_hash"}


def rows(service, method, field, value):
    r = call(service, method[0], method[1], {"params": {field: {"op": "eq", "value": value}}})
    return r if isinstance(r, list) else []


def play(service):
    """What each step gives, with the names of the flows in place of their sids, and all sids that were made."""
    known, said = {}, []

    def learn():
        for n in ("leaf", "mid", "top", "copy", "renamed", "broken"):
            for sid in rows(service, ("define", "flow_find"), "name", P + n): known.setdefault(sid, "leaf" if n == "renamed" else n)

    def steady(x):
        if isinstance(x, dict): return {k: ("a plan" if v else "") if k in ("last_plan", "plan_sid") else (steady(v) if k != "sid" or (v in known and "flow_sid" not in x) else "a sid") for k, v in x.items() if k not in SKIP}
        if isinstance(x, list): return [steady(v) for v in x]
        return "@" + known[x] if isinstance(x, str) and x in known else x

    def filled(x):
        if isinstance(x, dict): return {k: filled(v) for k, v in x.items()}
        if isinstance(x, list): return [filled(v) for v in x]
        return next((s for s, n in known.items() if n == x[1:]), x) if isinstance(x, str) and x.startswith("@") else x

    try:
        for domain, method, params in STEPS:
            answer = call(service, domain, method, filled(params))
            learn()
            text = json.dumps(steady(answer), sort_keys=True)
            for sid, n in known.items(): text = text.replace(f"'{sid}'", f"'@{n}'").replace(f"flow {sid}", f"flow @{n}")
            said.append(json.loads(text))
    finally:
        if service == RUST: clean(service, known)
    return said


def clean(service, known):
    """Only what belongs to the sids that this made."""
    for sid in known:
        for r in rows(service, ("define", "flow_revision_find"), "flow_sid", sid): call(service, "define", "flow_revision_delete", {"sid": r})
        for r in rows(service, ("check", "plan_find"), "flow_sid", sid): call(service, "check", "plan_delete", {"sid": r})
    for _ in range(3):
        for sid in known: call(service, "define", "flow_remove", {"flow_sid": sid})
    left = [s for s in known for m, f in ((("define", "flow_revision_find"), "flow_sid"), (("check", "plan_find"), "flow_sid")) if rows(service, m, f, s)]
    left += [f["name"] for f in call(service, "define", "flow_list_full", {}) if f["name"].startswith(P)]
    print("nothing of the test is left in the Rust service" if not left else f"LEFT in the Rust service: {left}")


def main():
    if [f for f in call(RUST, "define", "flow_list_full", {}) if f["name"].startswith(P)]: sys.exit(f"flows named {P}* are there already: another run?")
    with running() as blood:
        mine = play(blood)
    theirs = play(RUST)
    bad = 0
    for i, ((_, method, params), a, b) in enumerate(zip(STEPS, theirs, mine)):
        if a == b: continue
        bad += 1
        print(f"{i} {method} {json.dumps(params)[:150]}")
        keys = [k for k in a if a.get(k) != b.get(k)] if isinstance(a, dict) and isinstance(b, dict) else []
        for k in keys[:3]: print(f"   {k}\n      rust  {json.dumps(a.get(k))[:330]}\n      blood {json.dumps(b.get(k))[:330]}")
        if not keys: print(f"      rust  {json.dumps(a)[:400]}\n      blood {json.dumps(b)[:400]}")
    print(f"{len(STEPS) - bad} of {len(STEPS)} changes the same")
    sys.exit(1 if bad else 0)


main()
