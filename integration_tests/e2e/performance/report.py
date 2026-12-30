#!/usr/bin/env python3
"""Runs the scenario `performance` and writes docs/performance.md from what its flows gave. report.py [RUN_ID ...] reads
runs that are there already."""
import datetime, json, os, re, statistics as st, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(f"{HERE}/../../..")
SOCKET = os.path.expanduser("~/hero/var/sockets/local/hero_router/rpc.sock")
WHO = ["musl", "glibc", "blood"]; TITLE = {"musl": "Rust, published", "glibc": "Rust, glibc", "blood": "Blood"}
CASES = {"ping": "ping", "flow_get": "read a flow of 60 steps", "list": "list 100 of the flows", "events": "events of a run of 50 rounds", "check": "check a flow of 60 steps", "import": "import a small flow",
         "log_insert": "write a log line", "log_find": "find 50 log lines", "run_math": "run: four sums", "run_calls": "run: 20 calls in a row", "run_each": "run: 50 rounds, 8 at a time"}
def rpc(domain, method, params):
    out = subprocess.run(["curl", "-sS", "-m", "20", "--unix-socket", SOCKET, f"http://x/local/hero_reflex/api/{domain}/rpc", "--data-binary", "@-"],
                         input=json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}), capture_output=True, text=True).stdout
    d = json.loads(out)
    if "error" in d: sys.exit(f"{method}: {d['error']}")
    return d["result"]
ids = sys.argv[1:]
if not ids:
    p = subprocess.run(["lab", "test", "--hflow", "--scenario", "performance", ROOT], capture_output=True, text=True)
    for l in p.stdout.splitlines():
        if re.search(r"PASS|FAIL|SKIP|passed", l): print(l)
    ids = re.findall(r"\.hflow\s+run (\w+)", p.stdout)
    if p.returncode: print(p.stdout[-6000:], p.stderr[-2000:]); sys.exit(1)
lines = []
def walk(v):
    if isinstance(v, dict): [walk(x) for x in v.values()]
    elif isinstance(v, list): [walk(x) for x in v]
    elif isinstance(v, str) and v.startswith("{"): lines.extend(json.loads(l) for l in v.splitlines() if l.startswith("{"))
for i in ids:
    ref = (rpc("run", "run_inspect", {"run_sid": i})["run"].get("outputs") or {}).get("ref")
    if not ref: continue
    p = rpc("run", "run_payload", {"req": {"run_sid": i, "ref": ref, "offset": 0, "limit": 4000000}})
    text = p.get("content") or p.get("data") or p.get("text") or json.dumps(p)
    walk(json.loads(text) if isinstance(text, str) else text)
one = {(d["step"], d["who"]): d for d in lines if d["step"] != "run"}
g = {}
for d in lines:
    if d["step"] == "run": g.setdefault((d["case"], d["conns"]), {}).setdefault(d["who"], []).append(d)
med = lambda d, k: st.median(x[k] for x in d)
ver = subprocess.run([f"{ROOT}/target/hreflex", "--version"], capture_output=True, text=True).stdout.strip().splitlines()[0]
out = ["# Performance: Rust and Blood side by side", "",
       f"Measured {datetime.date.today()} by `integration_tests/e2e/performance/report.py`, which writes this page. Blood: {ver}, a release build.", "",
       "## Requests per second", "", "| Case | At once | " + " | ".join(TITLE[w] for w in WHO) + " | Blood / published | Blood / glibc |", "|---|--:|--:|--:|--:|--:|--:|"]
span = lambda d: f"{med(d,'per_second'):,.0f} ({min(x['per_second'] for x in d):,.0f} to {max(x['per_second'] for x in d):,.0f})"
times = lambda a, b: f"{a/b:.1f}×" if b else "-"
for (c, n), d in g.items(): out.append(f"| {CASES[c]} | {n} | " + " | ".join(span(d[w]) for w in WHO) + f" | {times(med(d['blood'],'per_second'), med(d['musl'],'per_second'))} | {times(med(d['blood'],'per_second'), med(d['glibc'],'per_second'))} |")
bad = sum(x["wrong"] + x["broken"] for x in lines if x["step"] == "run"); good = sum(x["good"] for x in lines if x["step"] == "run")
out += ["", f"The median of {max(len(x) for d in g.values() for x in d.values())} runs each, with the lowest and highest. {good:,} answers were read; {bad} were wrong or missing.", "",
        "## Processor time and waiting time", "", "| Case | At once | CPU ms: " + " | CPU ms: ".join(TITLE[w] for w in WHO) + " | p50 / p99 ms: " + " | p50 / p99 ms: ".join(TITLE[w] for w in WHO) + " |", "|---|--:|--:|--:|--:|--:|--:|--:|"]
wait = lambda d: f"{med(d,'p50_us')/1000:,.1f} / {med(d,'p99_us')/1000:,.1f}"
for (c, n), d in g.items(): out.append(f"| {CASES[c]} | {n} | " + " | ".join(f"{med(d[w],'cpu_us')/1000:,.2f}" for w in WHO) + " | " + " | ".join(wait(d[w]) for w in WHO) + " |")
out += ["", "CPU is that of the service itself, per request, without the router and hero_proc.", "", "## Memory, disk and start", "", "| | " + " | ".join(TITLE[w] for w in WHO) + " |", "|---|--:|--:|--:|"]
for label, step, k in [("Size of the program, MB", "start", "program_mb"), ("From start to the first answer, ms", "start", "start_ms"), ("Memory after the start, MB", "start", "own_mb"), ("Memory with the flows stored, MB", "prepared", "own_mb"),
                       ("Memory after the load, MB", "rest", "own_mb"), ("The same with the pages of the program, MB", "rest", "total_mb"), ("Highest, with the pages of the program, MB", "rest", "peak_mb"), ("CPU at rest, %", "rest", "cpu_percent"), ("Threads", "rest", "threads"), ("Disk after the load, MB", "rest", "disk_mb")]:
    if all((step, w) in one for w in WHO): out.append(f"| {label} | " + " | ".join(f"{one[(step, w)][k]:,}" for w in WHO) + " |")
note = f"{HERE}/notes.md"
if os.path.exists(note): out += ["", open(note).read().strip()]
os.makedirs(f"{ROOT}/docs", exist_ok=True); open(f"{ROOT}/docs/performance.md", "w").write("\n".join(out) + "\n")
json.dump(lines, open(f"{ROOT}/target/performance.json", "w"))
print("\n".join(out))
