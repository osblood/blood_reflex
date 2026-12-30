#!/usr/bin/env python3
"""Which is faster: this service or the one in Rust? A bit over a minute, both as release builds.

  speed.py            the table, with what it was in docs/speed.json
  speed.py --save     also writes them there, and the table in docs/speed.md: what later runs are measured against

Each runs in a container that is a Hero of its own, with the hero_proc and hero_router of this machine, on the same processors.
They get the same flows and the same questions, in turns (Rust, Blood, Blood, Rust). Compare how
many times faster Blood is, not the numbers themselves: those go up and down with the work on this machine. The work in the containers is done by
integration_tests/e2e/performance/measure.sh, as in the large measurement (docs/performance.md); this is the small one.
"""
import concurrent.futures, datetime, json, os, statistics as st, subprocess, sys
import service

IMAGE, SECONDS, FLOWS = "localhost/test_communicator_box:1", "1", "100"
SAVED, PAGE = service.repo / "docs/speed.json", service.repo / "docs/speed.md"
CASES = {"ping 1": "ping, one caller", "ping 32": "ping", "flow_get 8": "read a flow of 60 steps", "list 8": "list 100 flows", "check 8": "check a flow of 60 steps", "import 8": "store a small flow",
         "log_insert 8": "write a log line", "log_find 8": "find 50 log lines", "run_math 8": "run: four sums", "run_calls 8": "run: 20 calls in a row", "run_each 2": "run: 50 rounds, 8 at a time"}
BOX = {"rust": "test_blood_reflex_speed_rust", "blood": "test_blood_reflex_speed_blood"}
START = {"rust": "hero_reflex --server", "blood": "hreflex --server hero_reflex /home/hero/reflex/reflex.sqlite"}


def podman(*args, check=True):
    r = subprocess.run(["podman", *map(str, args)], capture_output=True, text=True)
    if check and r.returncode:
        raise SystemExit(f"podman {' '.join(map(str, args))[:200]}: {r.stderr.strip()[-600:]}")
    return r.stdout


def measure(who, *args):
    return [json.loads(l) for l in podman("exec", BOX[who], "measure.sh", *args).splitlines() if l.startswith("{")]


def up(who, program):
    bin = service.home / "hero/bin"
    files = {"hero_proc": bin / "hero_proc", "hero_router": bin / "hero_router", "load": service.repo / "target/load",
             "measure.sh": service.repo / "integration_tests/e2e/performance/measure.sh", "hero_reflex" if who == "rust" else "hreflex": program}
    mounts = [x for name, f in files.items() for x in ("-v", f"{f}:/opt/hero/bin/{name}:ro")]
    podman("run", "-d", "--rm", "--init", "--name", BOX[who], "--hostname", BOX[who], "--network", "none", "--user", "hero", "--workdir", "/home/hero", "--memory", "4g", "--cpus", "8",
           "-e", "PATH=/opt/hero/bin:/usr/sbin:/usr/bin:/sbin:/bin", "-e", "HOME=/home/hero", *mounts, IMAGE, "taskset", "-c", "4,12", "hero_proc", "--server")
    return measure(who, "start", who, START[who]) + measure(who, "prepare", who, FLOWS)


def down():
    podman("rm", "-f", "-t", "2", "-i", *BOX.values(), check=False)


def commits(rust, blood):
    said = json.loads(subprocess.run([rust, "--info"], capture_output=True, text=True).stdout)["build"]["sha"]
    ours = subprocess.run([blood, "--version"], capture_output=True, text=True).stdout.split()[-1].strip(")")
    return said[:10], ours[:10]


def main():
    program = {"rust": os.path.realpath(service.rust_program()), "blood": service.repo / "target/hreflex"}
    if os.path.getsize(program["rust"]) > 250_000_000:
        sys.exit(f"{program['rust']} is a debug build: measure a release build (lab build . --release --no-farm --package hero_reflex_server, then copy it to {service.kept}/hero_reflex_release)")
    got = {c: {"rust": [], "blood": []} for c in CASES}
    down()
    try:
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            first = {w: {k: v for d in x for k, v in d.items()} for w, x in zip(program, pool.map(lambda w: up(w, program[w]), program))}
        for case in CASES:
            for who in ("rust", "blood", "blood", "rust"):
                got[case][who] += measure(who, "run", who, *case.split(), SECONDS)
    finally:
        down()
    old = json.loads(SAVED.read_text()) if SAVED.exists() else {}
    mid = lambda case, who, k: st.mean(x[k] for x in got[case][who])
    new = {}
    out = ["| What | At once | Rust, per second | Blood, per second | Blood is | Rust, CPU ms | Blood, CPU ms | CPU of Blood | Saved run: Blood is |", "|---|--:|--:|--:|--:|--:|--:|--:|--:|"]
    for case, name in CASES.items():
        r, b, rc, bc = mid(case, "rust", "per_second"), mid(case, "blood", "per_second"), mid(case, "rust", "cpu_us") / 1000, mid(case, "blood", "cpu_us") / 1000
        new[case] = {"rust": round(r, 1), "blood": round(b, 1), "rust_cpu_ms": round(rc, 3), "blood_cpu_ms": round(bc, 3)}
        was = old.get("cases", {}).get(case)
        since = f"{was['blood'] / was['rust']:.1f}×, CPU {was['rust_cpu_ms'] / was['blood_cpu_ms']:.1f}× less" if was and was["rust"] and was["blood_cpu_ms"] else "-"
        out.append(f"| {name} | {case.split()[1]} | {r:,.0f} | {b:,.0f} | {f'{b / r:.1f}×' if r else '-'} | {rc:.2f} | {bc:.2f} | {f'{rc / bc:.1f}× less' if bc else '-'} | {since} |")
    all_of = lambda who, k: [x[k] for c in got.values() for x in c[who]]
    wrong = {w: sum(all_of(w, "wrong")) + sum(all_of(w, "broken")) for w in program}
    mem = {w: max(all_of(w, "own_mb")) for w in program}
    out += ["", f"Highest memory: Rust {mem['rust']:.0f} MB, Blood {mem['blood']:.0f} MB. Program: Rust {first['rust']['program_mb']} MB, Blood {first['blood']['program_mb']} MB. Wrong answers: Rust {wrong['rust']}, Blood {wrong['blood']}. "
                f"Load of the machine at the end: {os.getloadavg()[0]:.0f} on {os.cpu_count()} processors.", "", "CPU ms is the time of a processor for one answer, in the service itself: it says more than answers per second when the machine is busy."]
    rust, blood = commits(program["rust"], program["blood"])
    head = f"Rust {rust}, Blood {blood}, both release builds, {datetime.date.today()}."
    print(head + "\n\n" + "\n".join(out))
    if "--save" in sys.argv:
        SAVED.write_text(json.dumps({"date": str(datetime.date.today()), "rust": rust, "blood": blood, "cases": new, "memory_mb": mem}, indent=1) + "\n")
        PAGE.write_text(f"# Speed: Rust and Blood in a minute\n\nWritten by `compatibility_test/speed.py --save`; without `--save` it measures against these numbers. {head}\n\n" + "\n".join(out) + "\n")
    return bool(wrong["blood"])


if __name__ == "__main__":
    sys.exit(main())
