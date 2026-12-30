#!/usr/bin/env python3
"""Is every method of hero_reflex here? The OpenRPC documents of the two running services, side by side: params, answers, types and
live streams of every method, also of those that are made from the schema (`flow_page`, `export`, `apply`). Then each method that
only reads is called, to see that none is without its work. (The ids cannot be compared: the name of the service is in them.)"""
import concurrent.futures, json, pathlib, subprocess, sys, time
from service import RUST, call, caller, plain, running, rust as start_rust

router = pathlib.Path.home() / "hero/var/sockets/local/hero_router/rpc.sock"


def document(service, domain):
    for _ in range(40):  # the router looks for new services now and then
        r = subprocess.run(["curl", "-s", "--max-time", "20", "--unix-socket", router, f"http://x/local/{service}/api/{domain}/openrpc.json"], capture_output=True, text=True)
        if r.stdout.startswith("{"):
            return json.loads(plain(r.stdout))
        time.sleep(0.5)
    sys.exit(f"no document of {service} {domain}: {r.stdout[:300]}")


def methods(service):
    r = subprocess.run([caller, "services", service], capture_output=True, text=True, timeout=60)
    return dict(line.split()[:2] for line in r.stdout.splitlines() if "/" in line.split(" ")[0])


READS = ("_get", "_list", "_list_full", "_exists", "_find", "_page", "_page_full", "_query", "_overview", "_status", "_stats", "/export", "/plan")


def main():
    start_rust()
    with running() as blood:
        rust = methods(RUST)
        for _ in range(60):  # the router looks for new services now and then
            here = methods(blood)
            if here:
                break
            time.sleep(1)
        wrong = [f"only in Rust: {m}" for m in rust if m not in here] + [f"only here: {m}" for m in here if m not in rust]
        for d in sorted({m.split("/")[0] for m in rust}):
            a, b = document(RUST, d), document(blood, d)
            for k in sorted({*a, *b} - {"methods"}):
                if a.get(k) != b.get(k):
                    wrong.append(f"{d}: another {k}: {json.dumps(a.get(k))[:300]} | {json.dumps(b.get(k))[:300]}")
            x, y = ({m["name"]: m for m in v["methods"]} for v in (a, b))
            wrong += [f"another schema: {d}/{m}: {json.dumps(x.get(m))[:300]} | {json.dumps(y.get(m))[:300]}" for m in sorted({*x, *y}) if x.get(m) != y.get(m)]
        asked = [m for m in here if m.endswith(READS)]
        with concurrent.futures.ThreadPoolExecutor(6) as pool:
            answers = list(pool.map(lambda m: call(blood, *m.split("/"), {}), asked))
        for m, said in zip(asked, answers):
            text = said.get("error", "") if isinstance(said, dict) else ""
            if "not written" in str(text) or "32601" in str(text):
                wrong.append(f"no work behind it: {m}: {text}")
    print("\n".join(wrong))
    print(f"{len(rust)} methods in Rust, {len(here)} here, {len(asked)} that read were called, {len(wrong)} wrong")
    return 1 if wrong or not rust else 0


if __name__ == "__main__":
    sys.exit(main())
