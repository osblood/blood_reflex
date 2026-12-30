#!/usr/bin/env python3
"""Asks, here and at the Rust service: compile, choose, write, run and judge. Then here alone what keeps a flow: an ask that runs, and the same again from the cache.

Real models answer; it costs about a cent. The Rust service only gets what it does not keep, and one flow `test_asks` that goes again.
"""
import concurrent.futures, sys, time
from service import NAME, RUST, call, running

REQUEST = "How many services does hero_proc on this machine run?"
FLOW = "flow test_asks \"A test, goes again\"\ninput n: int = 2\nall = n + 1\nnone = [1].filter(x, x > n)\noutput all\noutput none\n"
bad = 0


def check(what, ok, more=""):
    global bad
    bad += not ok
    print("ok " if ok else "BAD", what, more if not ok or len(str(more)) < 90 else "", flush=True)


def both(method, req):
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        return list(pool.map(lambda s: call(s, "compose", method, {"req": req}), (RUST, NAME)))


def same_fields(what, a, b):
    check(f"{what}: the same fields", sorted(a) == sorted(b), sorted(set(a) ^ set(b)))


def ask(more):
    t = time.time()
    r = call(NAME, "compose", "compose_ask", {"req": {"request": REQUEST, "mode": "run", "allow_mutating": False, **more}})
    print("   ", r.get("status"), "|", (r.get("error") or "")[:300], "| rounds", len(r.get("rounds", [])), "|", r.get("cache"), "|", (r.get("outcome") or {}).get("outputs_json", "")[:200], f"| {time.time() - t:.1f} s")
    return r


with running():
    for q in ({"request": " "}, {"request": "x", "allow_methods": ["hero_proc"]}, {"request": "x", "allow_methods": ["nobody/a/b"]}, {"request": "x", "allow_services": ["hero_code"], "allow_methods": ["hero_proc/jobs/*"]}):
        a, b = both("compose_ask", {"mode": "compile", **q})
        check(f"refused the same: {a.get('error', '')[:70]}", a == b and "error" in a, (a, b))
    a, b = both("compose_verify", {"request": "x"})
    check("verify needs something to judge", a == b, (a, b))
    a, b = both("compose_run", {"flow": FLOW.replace("n + 1", "n + nobody"), "note": "test"})
    check("a flow that is wrong is not started", {**a, "elapsed_ms": 0, "flow_sid": ""} == {**b, "elapsed_ms": 0, "flow_sid": ""}, (a, b))
    a, b = both("compose_run", {"flow": FLOW, "inputs": "{\"n\": 5}", "label": "test_asks", "parent": "nobody", "parent_step": "one"})
    check("it runs", a.get("status") == b.get("status") == "succeeded" and a["outputs"] == b["outputs"], (a, b))
    same_fields("run", a, b)
    runs = [call(s, "run", "run_get", {"sid": r["run_sid"]}) for s, r in ((RUST, a), (NAME, b))]
    check("its parent is kept", runs[0].get("parent_run") == runs[1].get("parent_run") == "nobody/one", [r.get("parent_run") for r in runs])
    v = both("compose_verify", {"request": "add one to five", "expect": "all is 6", "run_sid": b["run_sid"]})[1:] + [call(RUST, "compose", "compose_verify", {"req": {"request": "add one to five", "expect": "all is 6", "run_sid": a["run_sid"]}})]
    check("a finished run is judged", all(x.get("verdict", {}).get("ok") for x in v), v)
    for r in ((RUST, a), (NAME, b)):
        call(r[0], "run", "run_remove", {"run_sid": r[1]["run_sid"]})
        call(r[0], "define", "flow_remove", {"flow_sid": r[1]["flow_sid"]})

    a, b = both("compose_ask", {"request": REQUEST, "mode": "compile", "allow_mutating": False, "checked": False})
    same_fields("compile", a, b)
    check("both compile it", a.get("status") == b.get("status") == "done", (a.get("error"), b.get("error")))
    a, b = both("compose_find", {"request": REQUEST, "allow_mutating": False})
    same_fields("find", a, b)
    print("    found:", [(x.get("served"), len(x.get("flows", [])), x["draft"]["status"]) for x in (a, b)])
    a, b = both("compose_intent", {"request": REQUEST, "allow_mutating": False})
    same_fields("intent", a, b)
    check("both choose the same", [(p["module"], p["domains"]) for p in a.get("parts", [])] == [(p["module"], p["domains"]) for p in b.get("parts", [])], (a.get("parts"), b.get("parts")))
    a, b = both("compose_draft", {"request": REQUEST, "parts": a.get("parts", []), "allow_mutating": False})
    same_fields("draft", a, b)
    check("both write it", a.get("status") == b.get("status") == "valid", (a.get("error"), b.get("error")))

    for way in ("jjv", "jji"):
        a, b = both("compose_scoped", {"request": REQUEST, "approach": way})
        same_fields(f"scoped {way}", a, b)
        check(f"scoped {way}: the same place", [(p["module"], p["domain"], p["methods"]) for p in a["parts"]] == [(p["module"], p["domain"], p["methods"]) for p in b["parts"]] or len(a["parts"]) != len(b["parts"]), (a["parts"], b["parts"]))
        # Now and then a model names a method that is not there, at both services: then once more, three times at most.
        for _ in range(2):
            if not b["valid"]:
                print("    not valid, once more:", str(b["diagnostics"])[:160])
                b = call(NAME, "compose", "compose_scoped", {"req": {"request": REQUEST, "approach": way}})
        check(f"scoped {way}: it checks", b["valid"], (b["error"], b["diagnostics"], a["valid"], a["error"]))
        print("    context", a["context_chars"], b["context_chars"], "drafts", a["rounds"], b["rounds"])
    # About half of the time the model writes none that can be used, at both services.
    for seed in range(7, 15):
        if r := call(NAME, "compose", "compose_bench_prompts", {"req": {"count": 3, "seed": seed}}):
            break
    check("requests for the benchmark", isinstance(r, list) and 0 < len(r) <= 3 and all(x["expect"] and x["request"] for x in r), r)

    r = ask({"checked": False})
    check("an ask runs here", r.get("status") == "done" and r["outcome"]["outputs_json"], r.get("error"))
    time.sleep(8)
    r = ask({"checked": False})
    if "embedder unavailable" in r["cache"]["reason"]:
        print("    not tested: the cache learns nothing, no embedder runs on this machine")
    else:
        check("the second comes from the cache", r["cache"]["layer"] != "miss", r["cache"])
    r = ask({"checked": False, "contract_only": True})
    check("a sealed ask tells no value", r.get("outcome") and not r["outcome"]["outputs_json"] and r.get("output_schema"), r)
    kept = [f for f in call(NAME, "define", "flow_list_full", {}) if f["sid"] == r["flow_sid"]] if r.get("flow_sid") else []
    check("and its flow stays sealed", kept and kept[0].get("sealed"), (r.get("flow_sid"), [f.get("sealed") for f in kept]))
sys.exit(bad > 0)
