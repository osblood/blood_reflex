#!/usr/bin/env python3
"""Asks the running hero_reflex one method with many arguments, to see what Rust answers. It only reads.

  ask.py DOMAIN METHOD < a JSON list of params
"""
import concurrent.futures, json, pathlib, subprocess, sys

caller = pathlib.Path(__file__).resolve().parents[2] / "blood_router/target/hrouter"


def ask(p):
    r = subprocess.run([caller, "call", "hero_reflex", sys.argv[1], sys.argv[2], json.dumps(p)], capture_output=True, text=True, timeout=60)
    return (r.stdout or r.stderr).strip()


params = json.load(sys.stdin)
with concurrent.futures.ThreadPoolExecutor(6) as pool:
    for p, said in zip(params, pool.map(ask, params)):
        print(json.dumps(p, ensure_ascii=False), "=>", said)
