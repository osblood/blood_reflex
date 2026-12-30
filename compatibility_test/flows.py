#!/usr/bin/env python3
"""Every flow of the running hero_reflex (Rust), put in this service: the text of both has to be the same, byte for byte.

  flows.py [FORMAT ...]     tomlflow, canonical, json, hflow, jsflow, pyflow; without one: those that are written

It only reads from the Rust service. What it puts in is in a new database of test_blood_reflex, which goes again.
"""
import concurrent.futures, difflib, json, sys
import service
from service import RUST, call, running

service.real_files = True  # the flows of this Hero, in a copy of its files


def steady(f, text):
    """Rust writes the arguments of a step as JSON in no fixed order; every other key has its place."""
    if f != "json" or not isinstance(text, str): return text
    return json.dumps(json.loads(text, object_pairs_hook=lambda kv: dict(sorted(kv) if all(isinstance(v, str) for _, v in kv) else kv)), indent=2, ensure_ascii=False)


def main():
    formats = sys.argv[1:] or ["canonical", "tomlflow", "json"]
    flows = call(RUST, "define", "flow_list_full", {})
    bad = 0
    with running() as blood, concurrent.futures.ThreadPoolExecutor(6) as pool:
        def one(flow):
            # A new row: it gets its own sid.
            sid = call(blood, "define", "flow_set", {"data": {k: v for k, v in flow.items() if k not in ("sid", "created_at", "updated_at")}})
            if not isinstance(sid, str): return [("flow_set", "a sid", sid)]
            said = []
            for f in formats:
                ask = lambda sid: {"req": {"flow_sid": sid, "revision": 0, "format": "tomlflow" if f == "canonical" else f, "canonical": f == "canonical"}}
                a, b = call(RUST, "define", "flow_export", ask(flow["sid"])), call(blood, "define", "flow_export", ask(sid))
                if steady(f, a) != steady(f, b): said.append((f, a, b))
                # The text of the one read and written by the other.
                if f in ("tomlflow", "json"):
                    c = call(blood, "define", "flow_convert", {"req": {"from": f, "to": f, "content": a}})
                    if c.get("errors") != [] or steady(f, c["content"]) != steady(f, a): said.append((f + " again", a, c.get("content", str(c)) or str(c)))
            return said
        for flow, said in zip(flows, pool.map(one, flows)):
            bad += bool(said)
            for f, a, b in said[: 3 if bad < 4 else 0]:
                print(f"{flow['name']} {f}:")
                print("\n".join(l[:200] for l in list(difflib.unified_diff(str(a).splitlines(), str(b).splitlines(), "rust", "blood", lineterm="", n=1))[:14]))
    print(f"{len(flows) - bad} of {len(flows)} flows the same in {', '.join(formats)}")
    sys.exit(1 if bad else 0)


main()
