#!/usr/bin/env python3
"""Every flow of the running hero_reflex (Rust), checked by both: the same diagnostics, nodes, edges, types, inputs and outputs.

  checks.py [--broken] [NAME ...]     --broken: each flow with one thing in it made wrong, too, and the documents of fix_texts.py

It stores nothing in the Rust service (`store: false`). The flows are put in a new database of test_blood_reflex, which goes again.
"""
import collections, concurrent.futures, json, re, sys
from fix_texts import DOCS
import service
from service import RUST, call, running

service.real_files = True  # the flows of this Hero, in a copy of its files

PARTS = ["valid", "diagnostics", "nodes", "edges", "types", "inputs", "outputs"]


def breaks(text):
    """The hflow text with one thing wrong, some ways: a method, an argument, an input type, a name, the end cut off."""
    out = []
    m = re.search(r"\b(\w+)\.(\w+)\.(\w+)\(", text)
    if m:
        out.append(("method", text[: m.start(3)] + m[3] + "x" + text[m.end(3) :]))
        out.append(("argument", text[: m.end()] + "nothing_like_it: 1, " + text[m.end() :]))
    m = re.search(r"^input (\w+): *(\w+)", text, re.M)
    if m:
        out.append(("input type", text[: m.start(2)] + ("int" if m[2] != "int" else "bool") + text[m.end(2) :]))
        out.append(("name", re.sub(rf"^input {m[1]}\b", f"input {m[1]}_other", text, count=1, flags=re.M)))
    out.append(("cut", text[: len(text) * 2 // 3]))
    return out


def steady(part, v):
    """What Rust gives in no fixed order, sorted."""
    if part in ("diagnostics", "types") and isinstance(v, list): return sorted(v, key=lambda x: json.dumps(x, sort_keys=True))
    return v


def main():
    names = [a for a in sys.argv[1:] if a != "--broken"]
    flows = [f for f in call(RUST, "define", "flow_list_full", {}) if not names or f["name"] in names]
    wrong, asked, kinds, said, fixes = 0, 0, collections.Counter(), collections.Counter(), collections.Counter()
    with running() as blood, concurrent.futures.ThreadPoolExecutor(6) as pool:
        put = lambda f: call(blood, "define", "flow_set", {"data": {k: v for k, v in f.items() if k not in ("sid", "created_at", "updated_at")}})
        for f, sid in zip(flows, pool.map(put, flows)):
            if not isinstance(sid, str): sys.exit(f"flow_set {f['name']}: {sid}")

        def one(job):
            ask = {"req": {"format": "tomlflow" if job[0] == "made up" else "hflow", "content": job[2], "save": False, "store": False}}
            return call(RUST, "check", "check_document", ask), call(blood, "check", "check_document", ask)

        jobs = []
        for f in flows:
            text = call(RUST, "define", "flow_export", {"req": {"flow_sid": f["sid"], "revision": 0, "format": "hflow", "canonical": False}})
            if not isinstance(text, str): continue
            jobs.append((f["name"], "as it is", text))
            if "--broken" in sys.argv: jobs += [(f["name"], how, t) for how, t in breaks(text)]
        if "--broken" in sys.argv: jobs += [("made up", how, text) for how, text in DOCS.items()]
        for (name, how, _), (a, b) in zip(jobs, pool.map(one, jobs)):
            asked += 1
            # What was compared: equal answers that say nothing prove nothing.
            said.update({"errors": "error" in a, "valid": bool(a.get("valid"))} | {p: len(a.get(p) or []) for p in PARTS[1:]})
            said.update({"code " + d["code"]: 1 for d in a.get("diagnostics") or []})
            fixes.update(f"{x['op']} {re.sub('[0-9]+', 'N', x['path'])} for {d['code']}" for d in a.get("diagnostics") or [] for x in d["fixes"])
            parts = ["error"] if "error" in a or "error" in b else PARTS
            other = [p for p in parts if steady(p, a.get(p)) != steady(p, b.get(p))]
            if not other: continue
            wrong += 1
            kinds.update(other)
            if wrong > 12: continue
            print(f"{name} ({how}): {', '.join(other)}")
            for p in other[:2]:
                x, y = steady(p, a.get(p)), steady(p, b.get(p))
                if isinstance(x, list) and isinstance(y, list):
                    x, y = [i for i in x if i not in y], [i for i in y if i not in x]
                    if not x and not y: print(f"   {p}: the same in another order"); continue
                    print(f"   rust  {len(x)}: {json.dumps(x[:1])[:420]}\n   blood {len(y)}: {json.dumps(y[:1])[:420]}")
                else: print(f"   rust  {json.dumps(x)[:300]}\n   blood {json.dumps(y)[:300]}")
    print("fixes in them: " + (", ".join(f"{n} {k}" for k, n in fixes.most_common()) or "none"))
    print(f"{asked - wrong} of {asked} checks the same" + (f"; not the same: {dict(kinds)}" if kinds else ""))
    print("in them: " + ", ".join(f"{n} {k}" for k, n in said.items() if n))
    sys.exit(1 if wrong else 0)


main()
