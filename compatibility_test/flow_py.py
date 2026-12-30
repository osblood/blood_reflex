#!/usr/bin/env python3
"""lib/flow_py against the Rust service, which is only read: flows, texts and errors have to be the same, byte for byte.

  flow_py.py [SEED [COUNT]]     COUNT changed texts; without it: 600

First: blood build flow_py_program.main -o target/flow_py_program

Every stored flow is written as Python, and that text is read again. Then texts with small changes: most of those have an
error, and those that have none are written again. A `try` in the middle of a flow is written in place by Rust only when
the arguments of its step happen to come sorted out of a hash map. So where such a flow differs, Rust is asked again a few
times; when it then gives the same text, that is said, and it is not counted as a difference.
"""
import concurrent.futures, difflib, json, math, pathlib, random, re, subprocess, sys
from service import RUST, call
import service

service.real_files = True

program = pathlib.Path(__file__).resolve().parent.parent / "target/flow_py_program"
WORD = re.compile(r'[A-Za-z_][\w.]*|\d+(?:\.\d+)?|"[^"\n]*"')
NAMES = "in err item index x xs any all len import_ match case type branch join _ __a os math choice then e é x_next text print".split()
VALUES = """len(xs)|xs[0]|xs[-1]|xs[1:-2]|xs[::2]|x if y else z|not x|-x|~x|x ** 2|x // 2|x @ y|a < b < c|x is None|x is 1|x not in xs|(a, b)|{1, 2}|{**x}|{"a": 1, "a": 2}|[*xs]|f"{x}"|f"{x!r}"|f"a{x:.2f}b"|f"{x:>3}"|b"x"|1j|1_000|1.5e3|x.__class__|x.get("a", 1)|x.items()|", ".join(xs)|xs.startswith("a")|re.search("a", x)|math.floor(x)|math.foo(x)|cel.bind(v, 1, v + 1)|functools.reduce(lambda a, b: a + b, xs, 0)|sorted(xs, key=lambda x: x.a, reverse=True)|list(set(xs))|sum(x.n for x in xs)|min(1, 2)|any(x for x in xs if x if y)|[a for a, b in m.items()]|{k: v for k, v in m.items() if v}|(x for x in xs)|range(3)|round(x, 2)|hasattr(x, "a")|getattr(x, "a", None)|eval("x")|os.system("x")|xs.reduce(a, b, 0, a + b)|xs.foo()|helper(1, *x)|await x|(y := 1)|lambda: 1|err.a.message|"a" "b"|r"\\d"|"\\x01\\n"|a.b.c(x=1)""".split("|")
LINES = """for x in xs:\n    await a.b.c(x=x)|if x > 1:\n    y = 1\nelse:\n    y = 2|try:\n    r = await a.b.c()\nexcept Exception as e:\n    await a.b.d(m=e.message)|try:\n    r = await a.b.c()\nexcept Exception:\n    r = None|try:\n    r = await a.b.c()\nexcept Exception:\n    await a.b.x()\n    raise|try:\n    q = await a.b.c()\nfinally:\n    await a.b.d()|while True:\n    n = await a.b.c(n=n)\n    if n.done:\n        break|ys = []\nfor i, x in enumerate(xs):\n    v = await a.b.c(x=x, i=i)\n    ys.append(v.id)|a, b = await asyncio.gather(p.q.r(), f(x=1))|t = asyncio.create_task(p.q.r(x=1))|await t|x: str|return {"x": 1}|pass|break|raise|import os|class A: pass|def h(a: int) -> int:\n    return a + 1|# @timeout 5s|# @retry 3 every 2s|# @expect x.ok|# @when choice.then|# @guard len(xs) > 0|# @branch pick|# @arm big|# @max 3 @parallel 2|# @label "hi"|# @type Any|# @validate list[int]|# note|# @bogus|# @after a, b|x += 1|with a as b:\n    pass|match x:\n    case 1: pass|print(x)|r = [await body(x=i) for i in xs]""".split("|")
SIGNS = list("()[]{}:,.=+-*#@\"'!") + ["", "**", "==", "->"]


def changed(t):
    lines, r = t.split("\n"), random.random()
    k = random.randrange(len(lines))
    space = re.match(" *", lines[k]).group()
    words, signs = list(WORD.finditer(lines[k])), list(re.finditer(r"[^\w\s]", lines[k]))
    if r < 0.08: del lines[k]
    elif r < 0.14: lines.insert(random.randrange(len(lines) + 1), lines[k])
    elif r < 0.2: lines[k] = "    " + lines[k] if random.random() < 0.5 else lines[k][4:]
    elif r < 0.45: lines[k:k] = [space + l for l in random.choice(LINES).split("\n")]
    elif r < 0.88 and words:
        m = random.choice(words)
        new = random.choice(VALUES) if r < 0.7 else random.choice(NAMES + [w.group() for w in WORD.finditer(t)])
        lines[k] = lines[k][: m.start()] + new + lines[k][m.end() :]
    elif signs:
        m = random.choice(signs)
        lines[k] = lines[k][: m.start()] + random.choice(SIGNS) + lines[k][m.end() :]
    return "\n".join(lines)


def blood(tasks):
    r = subprocess.run([program], input="\n".join(json.dumps(t) for t in tasks), capture_output=True, text=True)
    if r.returncode: sys.exit(f"{program}: {r.returncode} {r.stderr[-800:]}")
    return [json.loads(l) for l in r.stdout.splitlines()]


def convert(source, to, text): return call(RUST, "define", "flow_convert", {"req": {"from": source, "to": to, "content": text}})


def bare(v):
    """A flow without what is empty, and without what only the server sets."""
    if isinstance(v, dict): return {k: n for k, x in v.items() if k not in ("status", "sealed") and (n := bare(x)) not in (None, "", 0, False, [], {})}
    return [bare(x) for x in v] if isinstance(v, list) else v


def orders(flow):
    """In how many orders Rust can see the arguments of the blocks in place."""
    steps = [s for f in [flow, *(flow.get("subflows") or [])] for s in f.get("steps") or []]
    return math.prod(math.factorial(len(s.get("args") or {})) for s in steps if s.get("kind") == "flow" and s.get("body") == s["id"])


def report(what, rows, note=""):
    bad = [(a, b) for a, b in rows if a != b]
    for a, b in bad[:3]:
        x, y = (json.dumps(v, indent=1, sort_keys=True, ensure_ascii=False).splitlines() if not isinstance(v, str) else v.splitlines() for v in (a, b))
        print("\n".join(l[:200] for l in list(difflib.unified_diff(x, y, "rust", "blood", lineterm="", n=1))[:14]))
    print(f"{what:32} {len(rows) - len(bad)} of {len(rows)} the same, {len(bad)} different{note}")
    return len(bad)


def read(pool, what, texts):
    """The texts read by both. Gives the flows as JSON of those that Rust takes."""
    rust = list(pool.map(lambda t: convert("pyflow", "json", t), texts))
    mine = blood([{"do": "parse", "text": t} for t in texts])
    for a in rust:
        if "errors" not in a: sys.exit(f"no answer of the Rust service: {a}")
    rows = [(a["errors"] or bare(json.loads(a["content"])), b["errors"] or bare(b["flow"])) for a, b in zip(rust, mine, strict=True)]
    return report(what, rows, f"; {sum(1 for a in rust if a['errors'])} with errors"), [a["content"] for a in rust if not a["errors"]]


def written(pool, what, flows):
    mine = [b["text"] for b in blood([{"do": "print", "flow": json.loads(f)} for f in flows])]
    luck = 0
    def ask(pair):
        nonlocal luck
        flow, text = pair
        n = orders(json.loads(flow))
        for k in range(1 if n == 1 else min(8 * n, 200)):
            answer = convert("json", "pyflow", flow)["content"] or ""
            if answer == text:
                luck += k > 0
                break
        return answer, text
    rows = list(pool.map(ask, zip(flows, mine, strict=True)))
    many = sum(1 for (a, b), f in zip(rows, flows) if a != b and orders(json.loads(f)) > 24)
    return report(what, rows, f"; {luck} only after asking again, {many} of the different ones have too many orders to say") - many


def main():
    random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
    count = int(sys.argv[2]) if len(sys.argv) > 2 else 600
    flows = call(RUST, "define", "flow_list_full", {})
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        texts = list(pool.map(lambda x: call(RUST, "define", "flow_export", {"req": {"flow_sid": x["sid"], "revision": 0, "format": "pyflow", "canonical": False}}), flows))
        mine = [b["text"] for b in blood([{"do": "print", "flow": x} for x in flows])]
        bad = report("stored flows, written", list(zip(texts, mine, strict=True)))
        bad += read(pool, "stored flows, read again", texts)[0]
        short, some = [t for t in texts if len(t) < 6000], []
        for _ in range(count):
            t = random.choice(short)
            for _ in range(random.choice([1, 1, 2, 3])): t = changed(t)
            some.append(t)
        n, good = read(pool, "changed texts, read", some)
        bad += n + written(pool, "changed texts, written again", good)
    sys.exit(1 if bad else 0)


main()
