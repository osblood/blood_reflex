#!/usr/bin/env python3
"""What can be typed at many places of every flow of the running hero_reflex (Rust), asked of both: the same items in the same order.

  completes.py [--places N] [NAME ...]     --places: how many places of a flow (12), each in the whole text and in the text cut off there

Nothing is stored in the Rust service. The flows are put in a new database of test_blood_reflex, which goes again.
"""
import collections, concurrent.futures, json, random, sys
import service
from service import RUST, call, running

service.real_files = True  # the flows of this Hero, in a copy of its files

# Texts that no stored flow has: half-written calls, the names of nodes, fields, loops.
LINES = ["x = ", "x = hero_", "x = hero_proc.", "x = hero_proc.jobs.", "x = hero_proc.jobs.job_", "x = hero_proc.jobs.job_get(", "x = hero_proc.nothing.",
         "x = hero_proc.jobs.job_get(sid='a', ", "x = each list -> ", "x = each list -> hero_proc.jobs.job_get(sid=", "each list as i, v\ny = f(a=", "    ", "    no", "    node ",
         "    when list.", "output n = list.", "output n = size(l", "x = in.", "x = err.", "in", "node ", "x = hero_router.", "x = nothing(", "# text", "x = 'te", "é = "]


def places(text, n):
    """Line and column of `n` places: those behind a mark that starts something, and any others."""
    rows = text.split("\n")
    all_ = [(l + 1, c + 1) for l, row in enumerate(rows) for c in range(len(row) + 1)]
    marks = [(l, c) for l, c in all_ if c > 1 and rows[l - 1][c - 2] in ".(=, "]
    pick = random.Random(len(text))
    return sorted(set(pick.sample(marks, min(n // 2, len(marks))) + pick.sample(all_, min(n - n // 2, len(all_)))))


def cut(text, line, col):
    rows = text.split("\n")[:line]
    return "\n".join(rows[:-1] + [rows[-1][: col - 1]])


def cut_comments(text):
    """What is left of a text without its lines of comment."""
    return "".join(r for r in text.split("\n") if not r.lstrip().startswith("#")).strip()


def main():
    args = sys.argv[1:]
    n = int(args.pop(args.index("--places") + 1)) if "--places" in args else 12
    names = [a for a in args if not a.startswith("--")]
    flows = [f for f in call(RUST, "define", "flow_list_full", {}) if not names or f["name"] in names]
    wrong, stops, sites = 0, 0, collections.Counter()
    with running() as blood, concurrent.futures.ThreadPoolExecutor(8) as pool:
        # One by one: the order of the flows is that of their ids.
        for f in flows:
            sid = call(blood, "define", "flow_set", {"data": {k: v for k, v in f.items() if k not in ("sid", "created_at", "updated_at")}})
            if not isinstance(sid, str): sys.exit(f"flow_set {f['name']}: {sid}")

        def text_of(f): return f["name"], call(RUST, "define", "flow_export", {"req": {"flow_sid": f["sid"], "revision": 0, "format": "hflow", "canonical": False}})

        jobs = []
        for name, text in pool.map(text_of, flows):
            if not isinstance(text, str): continue
            for l, c in places(text, n):
                jobs += [(name, text, l, c, None), (name, cut(text, l, c), l, c, None)]
        head = "flow main\nnode local\ninput service: string\n\nlist = hero_proc.jobs.job_list(filter={service=service})\n"
        for line in LINES:
            text = head + line
            rows = text.split("\n")
            jobs += [("made up", text, len(rows), len(rows[-1]) + 1, node) for node in (None, "", "local", "nowhere")]
        jobs += [("made up", head, 0, 0, None), ("made up", head, 99, 99, None), ("made up", "", 1, 1, None)]

        def one(job):
            ask = {"req": {"content": job[1], "line": job[2], "column": job[3]} | ({} if job[4] is None else {"node": job[4]})}
            return call(RUST, "check", "check_complete", ask), call(blood, "check", "check_complete", ask)

        for (name, text, l, c, node), (a, b) in zip(jobs, pool.map(one, jobs)):
            sites.update([" + ".join(sorted({i["kind"] for i in a.get("items") or []})) or "nothing"])
            if a == b: continue
            # Rust stops on a text without any line of code, also an empty one. Here it gets an answer.
            if "-32051" in str(a.get("error")) and not cut_comments(text) and "error" not in b: stops += 1; continue
            wrong += 1
            if wrong > 12: continue
            row = (text.split("\n") + [""] * 99)[max(l, 1) - 1]
            print(f"{name} {l}:{c} node={node} {row[: max(c, 1) - 1][-60:]!r}")
            x, y = a.get("items"), b.get("items")
            if x is None or y is None or a.get("replace") != b.get("replace"): print(f"   rust  {json.dumps(a)[:200]}\n   blood {json.dumps(b)[:200]}"); continue
            p, q = [i for i in x if i not in y], [i for i in y if i not in x]
            print(f"   rust  {len(x)}, not in blood {len(p)}: {json.dumps(p[:1])[:300]}\n   blood {len(y)}, not in rust {len(q)}: {json.dumps(q[:1])[:300]}" if p or q else "   the same in another order")
    print(f"{len(jobs) - wrong - stops} of {len(jobs) - stops} completions the same; {stops} more where Rust stops with an error and this one answers")
    print("in them: " + ", ".join(f"{n} {k}" for k, n in sites.most_common()))
    sys.exit(1 if wrong else 0)


main()
