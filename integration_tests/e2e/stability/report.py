#!/usr/bin/env python3
"""Runs the scenario `stability` and writes docs/stability.md from what its flows gave. report.py [RUN_ID ...] reads runs that are there already."""
import datetime, json, os, re, statistics as st, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(f"{HERE}/../../..")
SOCKET = os.path.expanduser("~/hero/var/sockets/local/hero_router/rpc.sock")
WHO = ["musl", "glibc", "blood"]; TITLE = {"musl": "Rust, published", "glibc": "Rust, glibc", "blood": "Blood"}


def rpc(domain, method, params):
    out = subprocess.run(["curl", "-sS", "-m", "20", "--unix-socket", SOCKET, f"http://x/local/hero_reflex/api/{domain}/rpc", "--data-binary", "@-"],
                         input=json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}), capture_output=True, text=True).stdout
    d = json.loads(out)
    if "error" in d:
        sys.exit(f"{method}: {d['error']}")
    return d["result"]


ids, failed = sys.argv[1:], False
if not ids:
    p = subprocess.run(["lab", "test", "--hflow", "--scenario", "stability", ROOT], capture_output=True, text=True)
    open(f"{ROOT}/target/stability.out", "w").write(p.stdout + p.stderr)
    print("\n".join(l[:600] for l in p.stdout.splitlines() if re.search(r"PASS|FAIL|SKIP|passed", l)))
    ids, failed = re.findall(r"\.hflow\s+run (\w+)", p.stdout), p.returncode != 0
lines = []


def walk(v):
    if isinstance(v, (dict, list)):
        for x in v.values() if isinstance(v, dict) else v:
            walk(x)
    elif isinstance(v, str) and v.startswith("{"):
        lines.extend(json.loads(l) for l in v.splitlines() if l.startswith("{"))


for i in ids:
    ref = (rpc("run", "run_inspect", {"run_sid": i})["run"].get("outputs") or {}).get("ref")
    if ref:
        p = rpc("run", "run_payload", {"req": {"run_sid": i, "ref": ref, "offset": 0, "limit": 4000000}})
        text = p.get("content") or p.get("data") or p.get("text") or json.dumps(p)
        walk(json.loads(text) if isinstance(text, str) else text)
json.dump(lines, open(f"{ROOT}/target/stability.json", "w"))
of = lambda step, w: [d for d in lines if d["step"] == step and d["who"] == w]
head = lambda first: [f"| {first} | " + " | ".join(TITLE[w] for w in WHO) + " |", "|---|--:|--:|--:|"]
row = lambda name, f: f"| {name} | " + " | ".join(str(f(w)) for w in WHO) + " |"
soak = {w: sorted(of("soak", w), key=lambda d: (d["part"], d["round"])) for w in WHO}
out = ["# Stability: Rust and Blood under a long load", "", f"Measured {datetime.date.today()} by `integration_tests/e2e/stability/report.py`, which writes this page. All three are release builds, each in a Hero of its own, and they work at the same time on the same processors.", ""]
if all(soak.values()):
    mins = sum(d["seconds"] for d in soak["blood"]) / 60
    # Memory: how much more in the last quarter than in the one before it.
    def growth(w):
        n = max(1, len(soak[w]) // 4); a, b = soak[w][-2 * n:-n] or soak[w][:1], soak[w][-n:]
        return f"{st.mean(d['own_mb'] for d in b) - st.mean(d['own_mb'] for d in a):+.1f}"
    total = lambda w, k: sum(d[k] for d in soak[w])
    out += [f"## {mins:.0f} minutes of everything at once", "", "24 callers without a pause: three kinds of runs, reading, checking and storing flows, the log.", ""] + head("") + [
        row("Requests answered", lambda w: f"{total(w,'good'):,}"), row("Wrong or missing answers", lambda w: f"{total(w,'wrong') + total(w,'broken'):,}"), row("Runs finished", lambda w: f"{total(w,'runs'):,}"),
        row("Processor seconds used", lambda w: f"{total(w,'cpu_s'):,.0f}"), row("Memory after the first round, MB", lambda w: soak[w][0]["own_mb"]), row("Memory after the last round, MB", lambda w: soak[w][-1]["own_mb"]),
        row("Highest memory of a round, MB", lambda w: max(d["own_mb"] for d in soak[w])), row("Memory, last quarter against the one before, MB", growth),
        row("Open files, first and last round", lambda w: f"{soak[w][0]['files']} / {soak[w][-1]['files']}"), row("Threads, first and last round", lambda w: f"{soak[w][0]['threads']} / {soak[w][-1]['threads']}"),
        row("Disk at the end, MB", lambda w: f"{soak[w][-1]['disk_mb']:,}"), row("Disk per finished run, KB, with all that was stored beside it", lambda w: f"{sum(d['disk_more'] for d in soak[w]) * 1024 / max(1, total(w,'runs')):.1f}"), "",
        "### Is it as fast at the end as at the beginning?", "", "Per second: the median of the first five rounds → that of the last five.", ""] + head("Work")
    for c in soak["blood"][0]["per_second"]:
        out.append(row(c, lambda w: f"{st.median(d['per_second'][c] for d in soak[w][:5]):,.4g} → {st.median(d['per_second'][c] for d in soak[w][-5:]):,.4g}"))
    out += ["", "The slowest 1% took longer than, in ms (median of all rounds):", ""] + head("Work")
    for c in soak["blood"][0]["p99_ms"]:
        out.append(row(c, lambda w: (lambda x: "2,000 or more" if x >= 1999 else f"{x:,.0f}")(st.median(d['p99_ms'][c] for d in soak[w] if d['per_second'][c]) if any(d['per_second'][c] for d in soak[w]) else 0)))
    for w in WHO:
        said = sorted({s[:200] for d in soak[w] if d["wrong"] + d["broken"] for s in d["said"]})
        if said: out += ["", f"Wrong answers of {TITLE[w]}: " + "; ".join(f"`{s.strip()}`" for s in said[:4])]
if of("crash", "blood"):
    out += ["", "## Killed in the middle of work", "", "`kill -9` while eight callers store flows and eight start runs, then a new start.", ""] + head("") + [
        row("Times", lambda w: len(of("crash", w))), row("Flows that were answered before the kill", lambda w: sum(d["written"] for d in of("crash", w))), row("Of those lost", lambda w: sum(d["lost"] for d in of("crash", w))),
        row("From the start to the first answer, ms, median and longest", lambda w: f"{st.median(d['back_ms'] for d in of('crash', w)):.0f} / {max(d['back_ms'] for d in of('crash', w))}" if of("crash", w) else "-"), row("Runs that still go on after 20 s", lambda w: sum(d["still_running"] for d in of("crash", w)))]
if of("flood", "blood"):
    out += ["", "## Too much and broken", ""] + head("")
    at = {w: {(d["case"], d.get("conns")): d for d in of("flood", w)} for w in WHO}
    def said(d):
        if not d: return "-"
        if "per_second" in d: return f"{d['per_second']:,}/s, {d['wrong'] + d['broken']} {'refused: 64 runs is the most' if 'max_runs_active' in d['said'] else 'wrong'}, 99% in {d['p99_us']/1000:,.0f} ms"
        if "ms" in d: return f"{d['status']}, {d['ms']:,} ms"
        if "sent" in d: return f"{d['sent'] - d['not_refused']} of {d['sent']} refused"
        if "answers" in d: return ("answers" if d["answers"] else "DOES NOT ANSWER") + (", same process" if d["same_process"] else ", WAS STARTED AGAIN")
        return d.get("status", "-")
    for k in at["blood"]:
        out.append(row(f"{k[0]}" + (f", {k[1]} callers" if k[1] else ""), lambda w: said(at[w].get(k))))
if of("rest", "blood"):
    one = {w: of("rest", w)[0] for w in WHO if of("rest", w)}
    out += ["", "## Half a minute after it all", ""] + head("") + [row(n, lambda w: one.get(w, {}).get(k, "-")) for n, k in (("Memory, MB", "own_mb"), ("Highest, with the pages of the program, MB", "peak_mb"), ("CPU at rest, %", "cpu_percent"), ("Disk, MB", "disk_mb"))]
note = f"{HERE}/notes.md"
if os.path.exists(note): out += ["", open(note).read().strip()]
open(f"{ROOT}/docs/stability.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))
bad = sum(d["wrong"] + d["broken"] for d in soak["blood"]) + sum(d["lost"] + d["still_running"] for d in of("crash", "blood"))
sys.exit(1 if failed or bad else 0)
