#!/usr/bin/env python3
"""The same calls to the running hero_reflex (Rust) and to this service, and every difference in the answers.

  compare.py [DOMAIN ...]     domains with a file in steps/; without one: all

It starts target/hreflex under the name test_blood_reflex, with a new database, and stops it. The Rust service that
runs here is only read: a step that writes says so with `"writes": true`, and is asked of the Blood service alone.
A step is {"domain", "method", "params"}; "skip" names keys of the answer that may differ, such as times, and
"clock" says that the answer depends on the moment at which it is asked: the second, or what hero_router has just read again.
"""
import concurrent.futures, json, os, pathlib, shutil, subprocess, sys, time

here = pathlib.Path(__file__).resolve().parent
repo = here.parent
home = pathlib.Path.home()
name = "test_blood_reflex"
socket = home / f"hero/var/sockets/local/{name}/rpc_bin.sock"
data = home / f"hero/var/{name}"
caller = repo.parent / "blood_router/target/hrouter"


def ask(service, step):
    r = subprocess.run([caller, "call", service, step["domain"], step["method"], json.dumps(step.get("params", {}))], capture_output=True, text=True, timeout=60)
    if r.returncode:
        return {"error": r.stderr.strip().replace(name, "hero_reflex")}
    # The folders have the name of the service in them.
    return json.loads(r.stdout.replace(name, "hero_reflex"))


def without(x, skip):
    if isinstance(x, dict):
        return {k: without(v, skip) for k, v in x.items() if k not in skip}
    if isinstance(x, list):
        return [without(v, skip) for v in x]
    return x


def first_difference(a, b, at=""):
    if type(a) is not type(b) and not (isinstance(a, (int, float)) and isinstance(b, (int, float))):
        return f"{at}: {json.dumps(a)[:200]} | {json.dumps(b)[:200]}"
    if isinstance(a, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                return f"{at}.{k}: only in {'blood' if k not in a else 'rust'}"
            d = first_difference(a[k], b[k], f"{at}.{k}")
            if d:
                return d
        return None
    if isinstance(a, list):
        if len(a) != len(b):
            return f"{at}: {len(a)} | {len(b)} items"
        for i, (x, y) in enumerate(zip(a, b)):
            d = first_difference(x, y, f"{at}[{i}]")
            if d:
                return d
        return None
    return None if a == b else f"{at}: {json.dumps(a)[:200]} | {json.dumps(b)[:200]}"


def check(step):
    mine = ask(name, step)
    if step.get("writes"):
        failed = isinstance(mine, dict) and set(mine) == {"error"}
        return None if failed == bool(step.get("refused")) else f"answer: {json.dumps(mine)[:300]}"
    skip = set(step.get("skip", []))
    # An answer that depends on the second: both are asked again when it changed between them.
    for _ in range(4 if step.get("clock") else 1):
        said = first_difference(without(ask("hero_reflex", step), skip), without(mine, skip))
        if not said:
            return None
        mine = ask(name, step)
    return said


def main():
    if not caller.exists():
        sys.exit(f"{caller} is not there: make build in blood_router")
    files = [here / f"steps/{d}.json" for d in sys.argv[1:]] or sorted((here / "steps").glob("*.json"))
    data.mkdir(parents=True, exist_ok=True)
    base = data / f"compare_{os.getpid()}.sqlite"
    log = open(data / "compare.log", "w")
    server = subprocess.Popen([repo / "target/hreflex", "--server", name, base], stdout=log, stderr=log)
    bad = total = 0
    try:
        for _ in range(100):
            if socket.exists() or server.poll() is not None:
                break
            time.sleep(0.05)
        if not socket.exists():
            sys.exit(f"it does not start: see {data}/compare.log")
        for f in files:
            steps = json.loads(f.read_text())
            total += len(steps)
            # Steps that write come one after the other, in their order; the rest side by side.
            for s in [s for s in steps if s.get("writes")]:
                s["said"] = check(s)
            with concurrent.futures.ThreadPoolExecutor(6) as pool:
                rest = [s for s in steps if not s.get("writes")]
                for s, said in zip(rest, pool.map(check, rest)):
                    s["said"] = said
            wrong = [s for s in steps if s["said"]]
            bad += len(wrong)
            print(f"{f.stem:12} {len(steps) - len(wrong)} of {len(steps)} the same")
            for s in wrong[:12]:
                print(f"   {s['method']} {json.dumps(s.get('params', {}))[:120]}\n      rust | blood  {s['said']}")
    finally:
        server.terminate()
        server.wait(20)
        shutil.rmtree(home / f"hero/cfg/{name}_ai_profiles", ignore_errors=True)
        for f in [*data.glob(base.name + "*"), data / "limits.json"]:
            f.unlink(missing_ok=True)
    print(f"{total - bad} of {total} steps the same")
    sys.exit(1 if bad else 0)


main()
