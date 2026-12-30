#!/usr/bin/env python3
"""Which is faster: this service or the one in Rust? A bit over a minute, both as release builds.

  speed.py            the table, with what it was in docs/speed.json
  speed.py --save     also writes them there, and the table in docs/speed.md: what later runs are measured against
  speed.py NAME=PROGRAM ...   other builds of the Rust service, all at the same time beside Blood; about 45 seconds more for each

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
START = {"rust": "hero_reflex --server", "blood": "hreflex --server hero_reflex /home/hero/reflex/reflex.sqlite"}


def box(who):
    return f"test_blood_reflex_speed_{who}"


def kind(who):
    return "blood" if who == "blood" else "rust"


def podman(*args, check=True):
    r = subprocess.run(["podman", *map(str, args)], capture_output=True, text=True)
    if check and r.returncode:
        raise SystemExit(f"podman {' '.join(map(str, args))[:200]}: {r.stderr.strip()[-600:]}")
    return r.stdout


def measure(who, *args):
    return [json.loads(l) for l in podman("exec", box(who), "measure.sh", *args).splitlines() if l.startswith("{")]


def up(who, program):
    bin = service.home / "hero/bin"
    files = {"hero_proc": bin / "hero_proc", "hero_router": bin / "hero_router", "load": service.repo / "target/load",
             "measure.sh": service.repo / "integration_tests/e2e/performance/measure.sh", "hero_reflex" if kind(who) == "rust" else "hreflex": program}
    mounts = [x for name, f in files.items() for x in ("-v", f"{f}:/opt/hero/bin/{name}:ro")]
    podman("run", "-d", "--rm", "--init", "--name", box(who), "--hostname", box(who), "--network", "none", "--user", "hero", "--workdir", "/home/hero", "--memory", "4g", "--cpus", "8",
           "-e", "PATH=/opt/hero/bin:/usr/sbin:/usr/bin:/sbin:/bin", "-e", "HOME=/home/hero", *mounts, IMAGE, "taskset", "-c", "4,12", "hero_proc", "--server")
    return measure(who, "start", who, START[kind(who)]) + measure(who, "prepare", who, FLOWS)


def down(all):
    podman("rm", "-f", "-t", "2", "-i", *map(box, all), check=False)


def commit(who, program):
    if who == "blood":
        return subprocess.run([program, "--version"], capture_output=True, text=True).stdout.split()[-1].strip(")")[:10]
    said = json.loads(subprocess.run([program, "--info"], capture_output=True, text=True).stdout)["build"]
    return said["sha"][:10]


def table(all, got, old):
    """Rows for people, and the numbers to keep."""
    mid = lambda case, who, k: st.mean(x[k] for x in got[case][who])
    rust = [w for w in all if w != "blood"]
    title = {w: "Blood" if w == "blood" else "Rust" if rust == ["rust"] else f"Rust {w}" for w in all}
    out = ["| What | At once | " + " | ".join(f"{title[w]}, per second" for w in all) + " | " + " | ".join(f"Blood / {title[w]}" for w in rust) + " | " + " | ".join(f"{title[w]}, CPU ms" for w in all) + (" | Saved run: Blood / Rust |" if old else " |")]
    out.append("|---" + "|--:" * (out[0].count("|") - 2) + "|")
    new = {}
    for case, name in CASES.items():
        speed, cpu = {w: mid(case, w, "per_second") for w in all}, {w: mid(case, w, "cpu_us") / 1000 for w in all}
        new[case] = {"per_second": {w: round(v, 1) for w, v in speed.items()}, "cpu_ms": {w: round(v, 3) for w, v in cpu.items()}}
        was = old.get("cases", {}).get(case)
        cells = [name, case.split()[1]] + [f"{speed[w]:,.0f}" for w in all] + [f"{speed['blood'] / speed[w]:.1f}×" if speed[w] else "-" for w in rust] + [f"{cpu[w]:.2f}" for w in all]
        if old:
            cells.append(f"{was['per_second']['blood'] / was['per_second']['rust']:.1f}×" if was else "-")
        out.append("| " + " | ".join(cells) + " |")
    return out, new, title


def main():
    args = [a for a in sys.argv[1:] if a != "--save"]
    save = "--save" in sys.argv
    if any("=" not in a for a in args) or save and args:
        sys.exit(__doc__)
    program = {k: os.path.realpath(os.path.expanduser(v)) for k, v in (a.split("=", 1) for a in args)} or {"rust": os.path.realpath(service.rust_program())}
    program["blood"] = str(service.repo / "target/hreflex")
    for p in program.values():
        if os.path.getsize(p) > 250_000_000:
            sys.exit(f"{p} is a debug build: measure a release build (see README.md)")
    all = list(program)
    got = {c: {w: [] for w in all} for c in CASES}
    down(all)
    try:
        with concurrent.futures.ThreadPoolExecutor(len(all)) as pool:
            first = {w: {k: v for d in x for k, v in d.items()} for w, x in zip(all, pool.map(lambda w: up(w, program[w]), all))}
        for case in CASES:
            for who in all + all[::-1]:
                got[case][who] += measure(who, "run", who, *case.split(), SECONDS)
    finally:
        down(all)
    old = json.loads(SAVED.read_text()) if SAVED.exists() and not args else {}
    out, new, title = table(all, got, old)
    of = lambda who, k: [x[k] for c in got.values() for x in c[who]]
    mem = {w: max(of(w, "own_mb")) for w in all}
    wrong = {w: sum(of(w, "wrong")) + sum(of(w, "broken")) for w in all}
    out += ["", "| | " + " | ".join(title[w] for w in all) + " |", "|---" + "|--:" * len(all) + "|", "| Highest memory, MB | " + " | ".join(f"{mem[w]:.0f}" for w in all) + " |",
            "| Program, MB | " + " | ".join(str(first[w]["program_mb"]) for w in all) + " |", "| Wrong answers | " + " | ".join(str(wrong[w]) for w in all) + " |", "",
            f"Load of the machine at the end: {os.getloadavg()[0]:.0f} on {os.cpu_count()} processors. CPU ms is the time of a processor for one answer, in the service itself: it says more than answers per second when the machine is busy."]
    commits = {w: commit(w, p) for w, p in program.items()}
    head = ", ".join(f"{title[w]} {commits[w]}" for w in all) + f": all release builds, {datetime.date.today()}."
    print(head + "\n\n" + "\n".join(out))
    if save:
        SAVED.write_text(json.dumps({"date": str(datetime.date.today()), "commits": commits, "cases": new, "memory_mb": mem}, indent=1) + "\n")
        PAGE.write_text(f"# Speed: Rust and Blood in a minute\n\nWritten by `compatibility_test/speed.py --save`; without `--save` it measures beside these numbers. {head}\n\n" + "\n".join(out) + "\n")
    return bool(wrong["blood"])


if __name__ == "__main__":
    sys.exit(main())
