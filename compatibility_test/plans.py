#!/usr/bin/env python3
"""The plans that the running hero_reflex (Rust) stored, against those that this service makes of the same flows.

  plans.py [NAME ...]     flows; without one: every flow with a plan

A plan is what a run executes, so its document has to be the same, byte for byte, but for the signature. The Rust service is
only read. Two kinds are counted apart: a plan of before a change of the contracts it was checked against, of which only the
hashes differ, and a flow that cannot be planned any more, for which Rust now says the same (its test nodes are gone).
"""
import concurrent.futures, difflib, json, re, sys
import service
from service import RUST, call, running

service.real_files = True  # the flows of this Hero, in a copy of its files


def unsigned(document):
    return re.sub(r'issuer = "[0-9a-f]*"', 'issuer = ""', document)


def without_hashes(document):
    return re.sub(r'(catalog_hash|schema_hash|source_hash) = "[0-9a-f]*"', r'\1 = ""', unsigned(document))


def main():
    flows = call(RUST, "define", "flow_list_full", {})
    same = older = gone = 0
    other = []
    with running() as blood, concurrent.futures.ThreadPoolExecutor(6) as pool:
        put = lambda f: call(blood, "define", "flow_set", {"data": {k: v for k, v in f.items() if k not in ("sid", "created_at", "updated_at")}})
        sids = list(pool.map(put, flows))
        jobs = [(f, sid) for f, sid in zip(flows, sids) if f.get("last_plan") and (not sys.argv[1:] or f["name"] in sys.argv[1:])]

        def one(job):
            f, sid = job
            a = call(RUST, "check", "plan_get", {"sid": f["last_plan"]})
            r = call(blood, "check", "check_flow", {"flow_sid": sid})
            if not r.get("plan_sid"):
                text = call(RUST, "define", "flow_export", {"req": {"flow_sid": f["sid"], "revision": 0, "format": "json", "canonical": False}})
                now = call(RUST, "check", "check_document", {"req": {"format": "json", "content": text, "save": False, "store": False}})
                if now.get("valid") is False and now["diagnostics"] == r.get("diagnostics"): return a, None, "gone"
                return a, None, json.dumps([d for d in r.get("diagnostics", [r]) if d.get("severity") != "info"])[:300]
            again = call(blood, "check", "check_flow", {"flow_sid": sid})
            if again.get("plan_sid") != r["plan_sid"]: return a, None, "the second check made another plan"
            return a, call(blood, "check", "plan_get", {"sid": r["plan_sid"]}), ""

        for (f, _), (a, b, why) in zip(jobs, pool.map(one, jobs)):
            if why == "gone": gone += 1; continue
            if b is None: other.append((f["name"], why)); continue
            row = [k for k in ("flow_name", "flow_revision", "compiler_version", "cel_version", "dsl_version", "capabilities", "nodes", "edges", "inputs", "outputs", "warnings") if a[k] != b[k]]
            if len(a["body_plans"]) != len(b["body_plans"]): row.append("body_plans")
            if unsigned(a["document"]) == unsigned(b["document"]) and not row and a["pinned"] == b["pinned"]: same += 1
            elif without_hashes(a["document"]) == without_hashes(b["document"]) and not row: older += 1
            else:
                lines = [unsigned(x["document"]).replace(", ", ",\n").splitlines() for x in (a, b)]
                said = [l[:170] for l in difflib.unified_diff(*lines, "rust", "blood", lineterm="", n=0) if l[:1] in "+-"][2:8]
                other.append((f["name"], f"row: {row}\n      " + "\n      ".join(said)))
    for name, why in other[:12]: print(f"{name}: {why}")
    print(f"{same} of {len(jobs)} plans the same, {older} more but for the hashes of the contracts, {gone} cannot be planned now by either, {len(other)} not")
    sys.exit(1 if other else 0)


main()
