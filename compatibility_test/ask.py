#!/usr/bin/env python3
"""Asks the Rust service one method with many arguments, to see what it answers. It works on a copy of the files of this Hero.

  ask.py DOMAIN METHOD < a JSON list of params
"""
import concurrent.futures, json, sys
import service

service.real_files = True
params = json.load(sys.stdin)
with concurrent.futures.ThreadPoolExecutor(6) as pool:
    for p, said in zip(params, pool.map(lambda p: service.call(service.RUST, sys.argv[1], sys.argv[2], p), params)):
        print(json.dumps(p, ensure_ascii=False), "=>", json.dumps(said, ensure_ascii=False))
