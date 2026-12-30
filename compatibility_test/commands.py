#!/usr/bin/env python3
"""The command `flow start` of target/hreflex, against the service under test: what it prints, and how it ends."""
import json, os, subprocess, sys
from service import call, running

BIN = os.path.join(os.path.dirname(__file__), "..", "target", "hreflex")
bad = 0


def check(what, good, more=""):
    global bad
    bad += not good
    print("ok " if good else "WRONG", what, "" if good else more)


def ask(service, *args, **env):
    keep = {k: v for k, v in os.environ.items() if not k.startswith(("FLOW_", "HERO_VAULT"))}
    r = subprocess.run([BIN, *args], env={**keep, "HREFLEX_SERVICE": service, **env}, capture_output=True, text=True, timeout=30)
    return r.returncode, r.stdout.strip(), r.stderr.strip()


with running() as name:
    made = call(name, "define", "flow_import", {"req": {"format": "hflow", "content": 'flow test_blood_command "Test"\n\ninput n: int = 1\nm = n + 1\noutput m\n', "overwrite": True, "note": ""}})
    flow = made["flow_sid"]
    code, out, err = ask(name, "flow", "start", flow, FLOW_INPUTS='{"n": 41}', FLOW_LABEL="test_label")
    check("it starts and prints the run", code == 0 and out and not err, (code, out, err))
    run = call(name, "run", "run_wait", {"req": {"run_sid": out, "timeout_ms": 10000}})
    check("with its inputs and label", run["status"] == "succeeded" and "42" in run["outputs"]["preview"] and run["label"] == "test_label" and not run["acts_for"], run)
    for args, env, code_wanted, words in [
        (("flow",), {}, 1, "usage: hreflex flow start"),
        (("flow", "start"), {}, 1, "usage: hreflex flow start"),
        (("flow", "start", "--vault", "x", flow), {}, 1, "vault 'x': expected numeric vid"),
        (("flow", "start", flow), {"FLOW_INPUTS": "[1]"}, 1, "FLOW_INPUTS is not a JSON object"),
        (("flow", "start", flow), {"FLOW_ORIGIN": "{"}, 1, "FLOW_ORIGIN is not a RunOrigin"),
        (("flow", "start", "zzzz"), {}, 1, "zzzz"),
        (("flow", "start", flow), {"FLOW_INPUTS": '{"n": "x"}'}, 1, ""),
    ]:
        code, out, err = ask(name, *args, **env)
        check(f"refused: {err[:90]}", code == code_wanted and words in err and not out, (code, out, err))
sys.exit(bad)
