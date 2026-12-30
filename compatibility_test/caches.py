#!/usr/bin/env python3
"""The cache and the checked flows: what both services say to the same questions, and then what ours does with entries of its own.

  caches.py [--model]     with --model also a lookup that asks a small model once

It only reads from the Rust service: counts, lookups that find nothing, and which checked flow a request takes. What is stored
is in a new database of test_blood_reflex, which goes again.
"""
import json, sys
from service import RUST, call, running

ASKS = [
    "deploy an AI model", "Deploy Qwen/Qwen3-8B on a GPU.", "deploy my website", "I want to run llama 3 on a rented gpu", "list my AI models",
    "Two people talk.\n\nThe request: rent a GPU machine and serve google/gemma-3-4b-it", "show the last 20 log lines of the backup jobs", "what is the weather in Ghent",
]
bad = ran = 0


def check(what, good, *said):
    global bad, ran
    ran += 1
    if not good:
        bad += 1
        print(f"{what}:", *[str(s)[:900] for s in said], sep="\n   ")


def near(a, b):
    """The same, with numbers of a model that may differ a little from one call to the next."""
    if isinstance(a, float) or isinstance(b, float):
        return isinstance(a, (int, float)) and isinstance(b, (int, float)) and abs(a - b) < 0.02
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(near(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(map(near, a, b))
    return a == b


def steady(l):
    """A lookup without the time that it took."""
    if isinstance(l, dict) and isinstance(l.get("hit"), dict): l = dict(l, hit=without(l["hit"], "lookup_ms"))
    return without(l, "elapsed_ms")


def without(d, *names): return {k: v for k, v in d.items() if k not in names} if isinstance(d, dict) else d


def away():
    vectors = call("hero_router", "aimodels", "ai_embed", {"req": {"name": "embed", "texts": ["ping"]}})
    order = call("hero_router", "aimodels", "ai_rerank", {"req": {"name": "rerank", "query": "a", "documents": ["a", "b"]}})
    return "error" in vectors or "error" in order


def both(blood):
    for ns in ["default", "", "test_none"]:
        a, b = (call(s, "cache", "cache_stats", {"ns": ns}) for s in (RUST, blood))
        check(f"cache_stats {ns!r}", json.dumps(a) == json.dumps(b), a, b)
    empty = call(RUST, "cache", "cache_stats", {"ns": "default"}).get("entries") == 0
    for r in ["", "  ", *ASKS]:
        # An entry of the Rust one would be found there and not here.
        q = {"req": {"persona": "", "request": r, "ns": "default" if empty else "test_none", "profile": ""}}
        a, b = (steady(call(s, "cache", "cache_lookup", q)) for s in (RUST, blood))
        check(f"cache_lookup {r!r}", near(a, b), a, b)
    a, b = (call(s, "define", "flow_checked_list", {}) for s in (RUST, blood))
    a = [f for f in a if f["source"] == "library"]
    check("flow_checked_list", a and a == b, a, b)
    if away():
        return print("NOT COMPARED: flow_checked_match and lookups by meaning, for the embedder or the reranker does not answer: both services say [] to everything")
    for r in ASKS:
        a, b = (call(s, "define", "flow_checked_match", {"request": r}) for s in (RUST, blood))
        # The scores in the reason are those beside it.
        cut = lambda l: [dict(m, why=m["why"].split(" (cosine")[0]) for m in l] if isinstance(l, list) else l
        check(f"flow_checked_match {r!r}", near(cut(a), cut(b)), a, b)


def arg(name, role, kind, many=False): return {"name": name, "role": role, "kind": kind, "list": many, "secret": False}


ENTRY = {
    "ns": "test_caches", "cache_key": "test_key_1", "canonical": "Show the last {count} log lines of each hero_proc job in {jobs}.", "template": "show the last {count} log lines of the {jobs} jobs",
    "signature": [arg("count", "count", "int"), arg("jobs", "job", "string", True)], "scope": ["hero_proc"], "persona": "", "mutating": False, "flow_name": "test_caches_1", "flow_sid": "test_1",
    "flow": 'flow test_caches_1 "Logs"\ninput count: int = 20\ninput jobs: [string] = [\'backup\']\nx = count\noutput x\n', "page_template": "", "output_hash": "", "show_tips": "",
    "examples": [{"request": "show the last 20 log lines of the backup jobs", "template": "show the last {count} log lines of the {jobs} jobs", "masked": "", "args": '{"count":20,"jobs":["backup"]}', "question": "What do the backups say?", "layer": "compose", "score": 0.0, "at": 1795003200}],
    "status": "active", "hits": 0, "fails": 0, "last_hit": 0, "build_cost_usd": 0.5, "build_ms": 1000, "profile": "",
}


def ours(blood, with_model):
    sid = call(blood, "cache", "cache_entry_set", {"data": ENTRY})
    check("cache_entry_set", isinstance(sid, str), sid)
    look = lambda r, **more: call(blood, "cache", "cache_lookup", {"req": {"persona": "", "request": r, "ns": "test_caches", "profile": "", **more}})
    for r, layer, args in [
        ("Show the last 20 log lines of the backup jobs.", "exact", {"count": 20, "jobs": ["backup"]}),
        ("show the last 50 log lines of the sync and mail jobs", "masked", {"count": 50, "jobs": ["sync", "mail"]}),
    ]:
        l = look(r)
        hit = l.get("hit", {})
        check(f"lookup {r!r}", hit.get("entry_sid") == sid and hit.get("layer") == layer and json.loads(hit.get("inputs") or hit.get("args") or "{}") == args and l["calls"] == [], l)
    if with_model and away():
        print("NOT TESTED: a lookup by meaning, for there is no embedder")
    elif with_model:
        l = look("give me 7 lines of log for the job called mirror")
        check("lookup by meaning", l.get("hit", {}).get("entry_sid") == sid and l["candidates"] and len(l["calls"]) == 1, l)
        print("by meaning:", json.dumps(l["hit"]), "usd", l["cost_usd"])
    l = look("what is the weather in Ghent")
    check("lookup of something else", not l.get("hit", {}).get("entry_sid"), l)
    s = call(blood, "cache", "cache_stats", {"ns": "test_caches"})
    check("stats", (s.get("entries"), s.get("active"), s.get("examples")) == (1, 1, 1), s)
    r = call(blood, "cache", "cache_retire", {"req": {"sid": "test_none", "reason": "test"}})
    check("retire what is not there", "no CacheEntry 'test_none'" in str(r), r)
    check("retire", call(blood, "cache", "cache_retire", {"req": {"sid": sid, "reason": "test"}}) is True)
    l = look("Show the last 20 log lines of the backup jobs.")
    check("a retired entry is not found", not l.get("hit", {}).get("entry_sid"), l)
    r = call(blood, "cache", "cache_clear", {"ns": " "})
    check("clear without a name", "name the namespace" in str(r), r)
    check("clear", (n := call(blood, "cache", "cache_clear", {"ns": "test_caches"})) == 1, n)
    s = call(blood, "cache", "cache_stats", {"ns": "test_caches"})
    check("nothing is left", s.get("entries") == 0, s)


def marks(blood):
    flow = 'flow test_count "Count to two"\n\ninput n: int = 1\n\nx = n + 1\n\noutput x\n'
    mark = lambda **q: call(blood, "define", "flow_check", {"req": {"name": "", "cache_sid": "", "flow": "", "ok": True, "by": "", "note": "", "asks": [], **q}})
    for q, text in [({}, "needs one of name, cache_sid, flow"), ({"name": "test_none"}, "no stored, checked or library flow named 'test_none'"), ({"cache_sid": "test_none"}, "no cache entry 'test_none'"),
                    ({"flow": flow, "asks": ["count to {m}"]}, "is not an input of the flow"), ({"flow": "flow test_bad \"x\"\nx = nobody.is.here()\noutput x\n"}, "does not check here")]:
        r = mark(**q)
        check(f"flow_check {q}", text in str(r.get("error")), r)
    r = mark(flow=flow, asks=["count on from {n}"], by="test")
    check("flow_check", r.get("ok") is True and r["source"] == "person" and r["checked_by"] == "test" and r["mutating"] is False and r["services"] == [], r)
    l = call(blood, "define", "flow_checked_list", {})
    check("the newest is first", [f["name"] for f in l] == ["test_count", "deploy_ai_model"], l)
    again = mark(name="test_count", ok=False)
    check("un-check", again.get("ok") is False and again.get("sid") == r.get("sid") and again["asks"] == ["count on from {n}"], again)


def main():
    with running() as blood:
        both(blood)
        ours(blood, "--model" in sys.argv)
        marks(blood)
    print(f"{ran - bad} of {ran} good")
    sys.exit(1 if bad else 0)


main()
