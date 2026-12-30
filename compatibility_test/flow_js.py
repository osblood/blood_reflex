#!/usr/bin/env python3
"""lib/flow_js against the Rust service, which is only read: texts and errors have to be the same, byte for byte.

  flow_js.py [SEED [COUNT]]     COUNT changed texts of each kind; without it: 600

First: blood build flow_js_program.main -o target/flow_js_program

Every stored flow is written as JavaScript, and that text is read again. Then flows with small changes, in JavaScript and
in hflow: most of those have an error. The steps for a value that is set in the arms of a branch come from a hash map in
Rust, in no fixed order: where only the order of lines is another one, that is said, and it is not counted as a difference.
"""
import concurrent.futures, difflib, json, pathlib, random, re, subprocess, sys
from service import RUST, call
import service

service.real_files = True

program = pathlib.Path(__file__).resolve().parent.parent / "target/flow_js_program"
WORD = re.compile(r"[A-Za-z_]\w*|\d+(?:\.\d+)?")
SIGN = re.compile(r"===|!==|&&|\|\||\?\?|\+|<=|>=| < | > |\?\.|\.|!|:|,|\*")
WORDS = "await const let async function return if else try catch throw e item index in err x null true Promise.all size String xs rs push map do while for of a state 1 2.5 '' [] {}".split()
TAGS = ["@label \"x\"", "@node local", "@key 1", "@guard a", "@after a", "@when a.b", "@timeout 10s", "@retry 3 every 2s", "@retry x", "@max 5", "@parallel 1", "@mode collect", "@delay 5s", "@type {string[]}", "@validate {Job}", "@bogus", "@param {int} [n=1] - text", "@limits parallel 2", "@tags a, b", "@on_failure continue"]


def changed(t, tags):
    lines, words, r = t.split("\n"), list(WORD.finditer(t)), random.random()
    k = random.randrange(len(lines))
    if r < 0.5 and words:
        m = random.choice(words)
        w = random.choice(words).group() if random.random() < 0.6 else random.choice(WORDS)
        return t[: m.start()] + w + t[m.end() :]
    if r < 0.6: del lines[k]
    elif r < 0.7: lines.insert(random.randrange(len(lines)), lines[k])
    elif r < 0.8:
        other = random.randrange(len(lines))
        lines[k], lines[other] = lines[other], lines[k]
    elif r < 0.9 and tags: lines.insert(k, f"/** {random.choice(TAGS)} */")
    elif signs := list(SIGN.finditer(t)):
        m = random.choice(signs)
        return t[: m.start()] + random.choice(["===", "!==", "&&", "||", "??", "+", "-", "*", "%", "?.", ".", "!", ",", " in "]) + t[m.end() :]
    return "\n".join(lines)


def blood(tasks):
    r = subprocess.run([program], input="\n".join(json.dumps(t) for t in tasks), capture_output=True, text=True)
    if r.returncode: sys.exit(f"{program}: {r.returncode} {r.stderr[-800:]}")
    return [json.loads(l) for l in r.stdout.splitlines()]


def compare(what, rust, mine):
    bad = order = good = 0
    for a, b in zip(rust, mine, strict=True):
        if "errors" not in a: sys.exit(f"no answer of the Rust service: {a}")
        good += not a["errors"]
        if (a["errors"], a["content"] or "") == (b["errors"], b["content"]): continue
        x, y = a["errors"] or a["content"].splitlines(), b["errors"] or b["content"].splitlines()
        if sorted(x) == sorted(y): order += 1; continue
        bad += 1
        if bad < 4: print("\n".join(l[:200] for l in list(difflib.unified_diff(x, y, "rust", "blood", lineterm="", n=1))[:14]))
    print(f"{what:32} {len(rust) - bad - order} of {len(rust)} the same, {order} in another order, {bad} different; {good} without an error")
    return bad


def main():
    random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
    count = int(sys.argv[2]) if len(sys.argv) > 2 else 600
    flows = call(RUST, "define", "flow_list_full", {})
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        export = lambda f: list(pool.map(lambda x: call(RUST, "define", "flow_export", {"req": {"flow_sid": x["sid"], "revision": 0, "format": f, "canonical": False}}), flows))
        def both(what, f, texts):
            rust = list(pool.map(lambda t: call(RUST, "define", "flow_convert", {"req": {"from": f, "to": "hflow" if f == "jsflow" else "jsflow", "content": t}}), texts))
            return compare(what, rust, blood([{"from": f, "text": t} for t in texts]))
        js, hflow = export("jsflow"), export("hflow")
        row = lambda x: {k: v for k, v in x.items() if k not in ("sid", "created_at", "updated_at", "revision", "status", "last_plan", "author")}
        bad = compare("stored flows, written", [{"content": t, "errors": []} for t in js], blood([{"flow": row(x)} for x in flows]))
        bad += both("stored flows, read again", "jsflow", js)
        for f, texts in (("jsflow", js), ("hflow", hflow)):
            short = [t for t in texts if len(t) < 6000]
            some = []
            for _ in range(count):
                t = random.choice(short)
                for _ in range(random.choice([1, 1, 2, 3])): t = changed(t, f == "jsflow")
                some.append(t)
            bad += both(f"changed {f}", f, some)
    sys.exit(1 if bad else 0)


main()
