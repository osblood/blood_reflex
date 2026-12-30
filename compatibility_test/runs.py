#!/usr/bin/env python3
"""The same flows run in the running hero_reflex (Rust) and in this service: how each run ended, its steps, events, payloads
and views, and every difference. The calls go to the real services here.

  runs.py [WORD …]     only the flows with one of these words in the name

The flows are named test_blood_run_*. What this makes in the Rust service (flows, plans, runs) is deleted again, also after an error.
"""
import concurrent.futures, json, re, sys, time
from service import RUST, call, running

P = "test_blood_run_"
KEY = "test_blood_run"

# name: (text, inputs, more params of run_flow)
FLOWS = {
    "call": ("c = hero_proc.system.ping()\noutput c\n", {}, {}),
    "math": ("input n: int = 4\ninput name: string\n\ndouble = n * 2\nhello = 'hi ' + name\n\noutput double\noutput hello\n", {"name": "you"}, {"label": "with a label", "acts_for": "ab12ab12ab12ab12ab12ab12ab12ab12ab12ab12"}),
    "order": ("a = hero_proc.system.ping()\nb = hero_db.kvs.redis_dbsize(req={db=0})\n    after a\nc = hero_proc.system.ping()\n    after b\noutput c\n", {}, {}),
    "missing": ("s = hero_proc.jobs.service_get(sid='zzzz')\n    no retry\nt = hero_proc.system.ping()\n    after s\noutput t\n", {}, {}),
    "rescued": ("s = hero_proc.jobs.service_get(sid='zzzz')\n    no retry\nr = branch\n    ok: false\n    other: else\nt = 'saved'\n    when s.failed\noutput t\n", {}, {}),
    "retried": ("s = hero_proc.jobs.job_exists(sid='zzzz')\n    retry 3 every 50ms\n    expect s\noutput s\n", {}, {}),
    "branch": ("input n: int = 5\n\nsize = branch\n    big: n > 3\n    small: else\n\na = 'big one'\n    when size.big\nb = 'small one'\n    when size.small\nc = join size\n    big: a\n    small: b\noutput c\n", {}, {}),
    "each": ("input xs: [int] = [3, 1, 2]\n\nout = each xs -> one(n=item)\n    parallel 2\n    mode collect\noutput out\n\nflow one \"One\"\ninput n: int\np = hero_proc.system.ping()\nm = n * 10\n    after p\noutput m\n", {}, {}),
    "each_fails": ("input xs: [string] = ['zzzz', 'zzzy']\n\nout = each xs -> one(s=item)\n    parallel 1\n    mode fail_fast\noutput out\n\nflow one \"One\"\ninput s: string\np = hero_proc.jobs.service_get(sid=s)\n    no retry\noutput p\n", {}, {}),
    "loop": ("end = loop one(n=0) until item.n >= 3\n    max 5\noutput n = end.n\n\nflow one \"One\"\ninput n: int\nm = n + 1\noutput n = m\n", {}, {}),
    "loop_out": ("end = loop one(n=0) until item.n >= 9\n    max 3\noutput n = end.n\n\nflow one \"One\"\ninput n: int\nm = n + 1\noutput n = m\n", {}, {}),
    "sub": ("got = inner(k='x')\nmore = got.v + '!'\noutput more\n\nflow inner \"Inner\"\ninput k: string\nv = k + 'y'\noutput v\n", {}, {}),
    "store": (f"input value: string\n\nput = hero_db.kvs.redis_set(req={{key='{KEY}_a', value=value, db=0}})\nread = hero_db.kvs.redis_get(req={{key='{KEY}_a', db=0}})\n    after put\n\nfinally\ngone = hero_db.kvs.redis_del(req={{key='{KEY}_a', db=0}})\n\noutput read\n", {"value": "é'\n\"x"}, {}),
    "cleans": ("s = hero_proc.jobs.service_get(sid='zzzz')\n    no retry\noutput s\n\non fail\nf = hero_proc.system.ping()\n\nfinally\ng = hero_db.kvs.redis_dbsize(req={db=0})\n", {}, {}),
    "secret": (f"input token: string\n\ne = hero_db.kvs.redis_get(req={{key=token, db=0}})\n    no retry\nz = token + 'x'\noutput z\n", {"token": "very-secret-9"}, {}),
    "guard": ("input n: int = 0\n\na = 10 / n\nb = a + 1\noutput b\n", {}, {}),
    "guarded": ("input n: int = 0\n\nc = hero_proc.system.ping()\n    guard n > 0\noutput c\n", {}, {}),
    "folder": ("input run_sid: string = ''\n\nlist = hero_proc.jobs.service_list()\nn = size(list) > 3\noutput n\n", {}, {}),
    "bad_inputs": ("input n: int\ninput m: string = 'a'\noutput n\n", {"n": "text", "zz": 1}, {}),
    "no_inputs": ("input n: int\noutput n\n", {}, {}),
    "readonly": (f"d = hero_db.kvs.redis_del(req={{key='{KEY}_zz', db=0}})\noutput d\n", {}, {"allow_mutating": False}),
    "fence": ("a = hero_proc.system.ping()\noutput a\n", {}, {"allow_services": ["hero_db"]}),
    "fence_bad": ("a = hero_proc.system.ping()\noutput a\n", {}, {"allow_methods": ["hero_proc.system.ping"]}),
    "fence_ok": ("a = hero_proc.system.ping()\noutput a\n", {}, {"allow_methods": ["hero_proc/other/ping"]}),
    "sealed": ("a = hero_router.aimodels.ai_embed(req={name='embed', texts=['a']})\noutput a\n", {}, {"sealed": True}),
    "broken": ("a = hero_proc.system.nothing()\noutput a\n", {}, {}),
}

TIME = {"at", "started_at", "finished_at", "created_at", "updated_at", "duration_ms", "duration_s", "intent_at", "sent_at", "plan_hash", "schema_hash", "sid", "plan_sid", "last_seq", "seq", "rpc_id", "next_seq"}


def plain(v, names):
    if isinstance(v, dict):
        return {k: plain(x, names) for k, x in v.items() if k not in TIME}
    if isinstance(v, list):
        return [plain(x, names) for x in v]
    if isinstance(v, str):
        for a, b in names:
            v = re.sub(rf"(?<![0-9A-Za-z]){re.escape(a)}(?![0-9A-Za-z])", lambda _: b, v)  # a short id can also stand inside a hash
        v = re.sub(r"plan [0-9a-f]{64}", "plan HASH", v)
        # How long a call took, in a text.
        return re.sub(r"\b\d+ ms\b", "N ms", v)
    return v


def events(page):
    """Steps that go on at the same time are written in any order: compared without it."""
    return sorted((json.dumps(e, sort_keys=True) for e in page.get("events", [])))


def report(said):
    """Its lines without times, in any order, as steps of the same moment may stand in another one."""
    text = re.sub(r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d UTC", "TIME", said.get("text") or json.dumps(said))
    text = re.sub(r"\b[\d.]+ (ms|s)\b|#\d+\b", "N", text)
    return sorted(text.split("\n"))


def one(service, name):
    text, inputs, more = FLOWS[name]
    made = call(service, "define", "flow_import", {"req": {"format": "hflow", "content": f'flow {P}{name} "Test {name}"\n\n{text}', "overwrite": False, "note": ""}})
    if not made.get("flow_sid"):
        return {"import": made}, None, None
    flow = made["flow_sid"]
    said = call(service, "run", "run_flow", {"req": {"flow_sid": flow, "inputs": json.dumps(inputs), "label": "", **more}})
    names = [(flow, "FLOW")]
    run = said.get("run_sid")
    if not run:
        return plain({"start": said}, names), flow, None
    names.append((run, "RUN"))
    end = call(service, "run", "run_wait", {"req": {"run_sid": run, "timeout_ms": 20000}})
    page = call(service, "run", "run_events", {"req": {"run_sid": run, "limit": 2000}})
    look = call(service, "run", "run_inspect", {"run_sid": run})
    steps = sorted({(e["step_id"], e["iteration"]) for e in page.get("events", []) if e["step_id"]})
    out = {
        "started": said, "end": end, "inspect": look, "done": page.get("done"),
        "steps": [call(service, "run", "run_step", {"req": {"run_sid": run, "step_id": s, "iteration": i}}) for s, i in steps],
        "payloads": {k: call(service, "run", "run_payload", {"req": {"run_sid": run, "ref": end[k]["ref"]}}) for k in ("inputs", "outputs") if end.get(k, {}).get("ref")},
        "part": call(service, "run", "run_payload", {"req": {"run_sid": run, "ref": end.get("inputs", {}).get("ref", ""), "offset": 3, "limit": 7}}),
        "log": call(service, "run", "run_log", {"req": {"run_sid": run}}),
        "query": [r["status"] for r in call(service, "run", "run_query", {"req": {"flow_name": P + name, "status": [], "since": 0, "limit": 5}})],
        "overview": call(service, "run", "run_overview", {"req": {"flow_name": P + name, "outline": True, "per_flow": True, "since": 0, "until": 0}}),
        "report": report(call(service, "run", "run_report", {"run_sid": run})),
        "no step": call(service, "run", "run_step", {"req": {"run_sid": run, "step_id": "nope", "iteration": "x[1]"}}),
        "cancel": call(service, "run", "run_cancel", {"run_sid": run}).get("status"),
    }
    if name == "folder":
        # The id of the run is one of its inputs, so their hash is that of this run.
        names.append((end["inputs"]["content_hash"], "HASH"))
    out = plain(out, names)
    out["events"] = events(plain(page, names))
    return out, flow, run


def clean(service):
    """Everything of ours in the Rust service."""
    for o in call(service, "define", "flow_overview", {"req": {"query": P, "limit": 500}}) or []:
        if not o["name"].startswith(P):
            continue
        for r in call(service, "run", "run_query", {"req": {"flow_name": o["name"], "status": [], "since": 0, "limit": 500}}):
            call(service, "run", "run_remove", {"run_sid": r["sid"]})
        for p in call(service, "check", "plan_find", {"params": {"flow_sid": {"op": "eq", "value": o["sid"]}}}) or []:
            call(service, "check", "plan_delete", {"sid": p})
        call(service, "define", "flow_remove", {"flow_sid": o["sid"]})


def differences(a, b, at=""):
    if type(a) is type(b) and isinstance(a, dict):
        for k in sorted({*a, *b}):
            yield from differences(a.get(k, "—"), b.get(k, "—"), f"{at}.{k}")
    elif type(a) is type(b) and isinstance(a, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            yield from differences(x, y, f"{at}[{i}]")
    elif type(a) is type(b) and isinstance(a, list):
        yield f"{at}: {len(a)} in Rust, {len(b)} here", [x for x in a if x not in b][:6], [x for x in b if x not in a][:6]
    elif a != b:
        yield at, a, b


def main():
    words = sys.argv[1:]
    names = [n for n in FLOWS if not words or any(w in n for w in words)]
    same = 0
    began = time.time()
    with running() as blood:
        try:
            with concurrent.futures.ThreadPoolExecutor(6) as pool:
                rust = {n: pool.submit(one, RUST, n) for n in names}
                ours = {n: pool.submit(one, blood, n) for n in names}
                for n in names:
                    diffs = list(differences(rust[n].result()[0], ours[n].result()[0]))
                    same += not diffs
                    end = ours[n].result()[0].get("end", {}).get("status", "not started")
                    print(f"{'same' if not diffs else 'DIFFERENT'}  {n} ({end})")
                    for at, a, b in diffs[:12]:
                        print(f"   {at}\n      Rust  {json.dumps(a, ensure_ascii=False)[:700]}\n      here  {json.dumps(b, ensure_ascii=False)[:700]}")
        finally:
            clean(RUST)
    print(f"{same} of {len(names)} runs are the same, {time.time() - began:.0f} s")
    return 0 if same == len(names) else 1


if __name__ == "__main__":
    sys.exit(main())
