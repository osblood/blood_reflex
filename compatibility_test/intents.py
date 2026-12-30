#!/usr/bin/env python3
"""The intents of all checkouts and the search for domains: the same questions to the running hero_reflex and to ours.
It only reads. Nothing of a run is compared: that would write files and pay for a model."""
import json, os, pathlib, re, sys
import service

code = pathlib.Path(os.environ.get("PATH_CODE") or pathlib.Path.home() / "hero/code")
ALL = {"all": True}
ONE = {"repos": ["hero_reflex"]}
SEE = [
    ("intent_status", {"req": ONE}),
    ("intent_status", {"req": ALL}),
    ("intent_status", {"req": {"repos": ["hero_router", "hero_reflex", "hero_router"]}}),
    ("intent_status", {"req": {"repos": [str(code / "hero_reflex/crates")], "domain": "run"}}),
    ("intent_status", {"req": {"repos": ["hero_reflex"], "domain": "no_such"}}),
    ("intent_status", {"req": {}}),
    ("intent_status", {"req": {"repos": ["no_such_repo"]}}),
    ("intent_status", {"req": {"repos": ["/"]}}),
    ("intent_check", {"req": ONE}),
    ("intent_check", {"req": ALL}),
    ("intent_check", {"req": {"repos": ["hero_proc", "hero_db"], "domain": "jobs"}}),
    ("intent_plan", {"req": {"scope": ONE}}),
    ("intent_plan", {"req": {"scope": ALL}}),
    ("intent_plan", {"req": {"scope": ALL, "force": True}}),
    ("intent_plan", {"req": {"scope": ONE, "refine": True}}),
    ("intent_plan", {"req": {"scope": ONE, "reset": True}}),
    ("intent_plan", {"req": {"scope": ALL, "reset": True, "refine": True}}),
    ("intent_plan", {"req": {"scope": {"repos": ["hero_reflex"], "domain": "run"}, "reset": True}}),
    ("intent_plan", {"req": {"scope": {}}}),
    ("intent_active", {}),
    ("intent_progress", {"run_sid": "zzzz"}),
    ("intent_log", {"req": {"run_sid": "zzzz"}}),
    ("intent_cancel", {"run_sid": "zzzz"}),
]
RESEARCH = [
    ("domain_index_status", {}),
    ("domain_candidates", {"req": {"queries": []}}),
]


def plain(x):
    """Without the words of the TOML reader, which are of the library, and the order of two that are equal."""
    return re.sub(r"does not parse: .*?(?=\\n|\")", "does not parse", json.dumps(x, sort_keys=True, ensure_ascii=False))


def differ(a, b, at="", out=None):
    out = [] if out is None else out
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            differ(a.get(k), b.get(k), f"{at}.{k}", out)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            differ(x, y, f"{at}[{i}]", out)
    elif isinstance(a, str) and isinstance(b, str) and "\n" in a and a.count("\n") == b.count("\n"):
        for i, (x, y) in enumerate(zip(a.split("\n"), b.split("\n"))):
            differ(x, y, f"{at} line {i}", out)
    elif plain(a) != plain(b):
        out.append(f"{at}\n      rust  {str(a)[:300]}\n      blood {str(b)[:300]}")
    return out


bad = 0
with service.running() as ours:
    for domain, asked in [("intent_gen", SEE), ("research", RESEARCH)]:
        for method, params in asked:
            rust, blood = service.call(service.RUST, domain, method, params), service.call(ours, domain, method, params)
            if method == "domain_index_status":
                # How far the vectors are says nothing: each has its own.
                rust, blood = [{k: v for k, v in x.items() if k in ("domains", "texts", "models")} for x in (rust, blood)]
            found = differ(rust, blood)
            bad += bool(found)
            print("differs" if found else "same   ", method, json.dumps(params)[:90])
            for f in found[: int(os.environ.get("SHOW") or 6)]:
                print("   ", f)
print(f"{len(SEE) + len(RESEARCH) - bad} the same, {bad} differ")
sys.exit(bad > 0)
